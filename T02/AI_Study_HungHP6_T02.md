# AI Study – HungHP6 – T02: MCP architecture

- **Đề bài:** hiểu vai trò host, client, server và dựng một MCP server đơn giản. Bài mẫu: server tìm kiếm issue.
- **Công cụ:** Python 3.12, MCP Python SDK 2.4.1, MCP Inspector 2.21.0, Claude Code với Claude Sonnet 5.6
- **Ngày thực hiện:** 31/12/2026
- **Dữ liệu:** 10 issue giả lập của dự án TravelMate, không có dữ liệu khách hàng
- **Hỗ trợ AI:** Claude hỗ trợ viết code, chạy thử, chụp ảnh và soạn báo cáo

**Kết quả chính**

- Server [`issue-search`](server.py) có 2 tool, 2 resource và 1 prompt, chỉ đọc dữ liệu. Kiểm tra tự động đạt [13/13](results/test.txt).
- Ba client khác nhau đều gọi được server: MCP Inspector, Claude Code và client tự viết.
- Cùng một server chạy được qua stdio và Streamable HTTP. Client tự viết nhận kết quả giống hệt nhau ở hai cách.

![Tám bước gọi server bằng MCP Inspector](anh/demo.gif)

**Nội dung:** [1. Host, client, server](#1-host-client-server) · [2. Tools, resources, prompts](#2-tools-resources-prompts) · [3. stdio và Streamable HTTP](#3-stdio-và-streamable-http) · [4. Bằng chứng client gọi được server](#4-bằng-chứng-client-gọi-được-server) · [5. Tự kiểm tra](#5-tự-kiểm-tra) · [6. Giới hạn](#6-giới-hạn) · [7. Chạy lại](#7-chạy-lại)

## 1. Host, client, server

MCP (Model Context Protocol) là chuẩn chung để ứng dụng AI nối với công cụ và dữ liệu bên ngoài. Viết server một lần thì mọi ứng dụng hỗ trợ MCP đều dùng được.

```mermaid
flowchart LR
    U["Người dùng"] --> H
    subgraph H["HOST: Claude Code"]
        M["Model"]
        C1["Client A"]
        C2["Client B"]
    end
    C1 <-->|"MCP"| S1["SERVER: issue-search"]
    C2 <-->|"MCP"| S2["SERVER khác, ví dụ lịch"]
    S1 --> D["issues.json"]
```

| Vai trò | Là gì | Trong bài này |
|---|---|---|
| **Host** | Ứng dụng người dùng mở. Nó giữ model, xin phép người dùng và quyết định cho gọi gì | Claude Code, MCP Inspector |
| **Client** | Phần nằm trong host, lo nói chuyện với **một** server. Nối 3 server thì host có 3 client | Phần kết nối `issues` trong Claude Code; `Client` trong [client.py](client.py) |
| **Server** | Chương trình đưa ra tool, resource, prompt. Nó không chứa model và không thấy cả cuộc trò chuyện | [server.py](server.py) |

Khi người dùng hỏi "Có lỗi nào đang mở liên quan tới đặt phòng không?":

1. Host lấy danh sách tool từ server qua client và đưa cho model.
2. Model chọn `search_issues` và điền tham số. Model chỉ **đề nghị**, chưa chạy gì.
3. Host kiểm tra quyền, rồi client gửi `tools/call` tới server.
4. Server tìm trong `issues.json` và trả kết quả về.
5. Model đọc kết quả, gọi thêm `get_issue` nếu cần, rồi trả lời.

## 2. Tools, resources, prompts

Cách phân biệt nhanh nhất là hỏi **ai quyết định dùng nó**.

| | Tools | Resources | Prompts |
|---|---|---|---|
| **Ai quyết định dùng** | Model | Ứng dụng (host), thường do người dùng chọn đính kèm | Người dùng |
| **Là gì** | Hàm chạy khi được gọi, có thể gây thay đổi | Dữ liệu để đọc, có địa chỉ URI | Mẫu yêu cầu soạn sẵn, có chỗ điền |
| **Ví như** | Nhờ nhân viên đi làm một việc | Tài liệu trên kệ | Mẫu đơn in sẵn |
| **Trong server này** | `search_issues`, `get_issue` | `issues://guide`, `issues://{issue_id}` | `triage_issue` |
| **Lệnh MCP** | `tools/call` | `resources/read` | `prompts/get` |

**Vì sao chia như vậy trong bài này**

- Tìm issue là **tool** vì từ khóa thay đổi theo câu hỏi, model phải tự quyết định.
- Bảng quy ước là **resource** vì nội dung cố định, chỉ cần đọc, không cần tham số.
- Phân tích issue là **prompt** vì đây là việc lặp lại, người dùng muốn bấm một cái là có đúng mẫu câu hỏi.
- Một issue có cả ở tool lẫn resource: `get_issue` để model tự lấy, `issues://TM-1` để người dùng chủ động đính kèm.

Khi gọi mã không có thật, `get_issue` trả `isError` kèm cách sửa: "Không có issue TM-99. Hãy dùng search_issues để tìm mã đúng." Nhờ vậy model tự biết bước tiếp theo.

## 3. stdio và Streamable HTTP

Đây là hai "đường dây" chở cùng một loại tin nhắn. Các hàm trong server không đổi, chỉ khác dòng khởi động ở cuối [server.py](server.py).

| | stdio | Streamable HTTP |
|---|---|---|
| **Ai bật server** | Client tự bật như chương trình con, dùng xong thì tắt | Server chạy sẵn, client nối tới địa chỉ |
| **Server ở đâu** | Cùng máy với client | Máy này hoặc máy khác |
| **Số client** | Mỗi client một server riêng | Nhiều client dùng chung một server |
| **Đăng nhập** | Dùng quyền của người chạy trên máy | Phải có xác thực và HTTPS khi mở ra mạng |
| **Lỗi hay gặp** | In linh tinh ra stdout làm hỏng tin nhắn, vì stdout chính là đường dây | Quên xác thực, quên kiểm tra nguồn gọi (`Origin`) |
| **Lệnh trong bài** | `python server.py` | `python server.py --http` |

**Chọn thế nào**

- **stdio:** công cụ cá nhân, cần đọc file trên máy, đang phát triển và thử. Bài này mặc định dùng stdio.
- **Streamable HTTP:** cả nhóm dùng chung một server, server đặt trên máy chủ, hoặc host là ứng dụng web không bật được chương trình trên máy người dùng.

Ví dụ: tôi tự tra issue trên máy mình thì dùng stdio. Cả nhóm TravelMate cùng tra một kho issue thì chạy một server HTTP có đăng nhập.

**Đã thử:** bản HTTP trả lời giống bản stdio ([stdio](results/client_stdio.txt), [HTTP](results/client_http.txt), chỉ khác dòng đầu ghi cách nối). Yêu cầu giả làm trang web lạ (`Origin: http://evil.example`) bị từ chối với mã 403.

Tài liệu cũ còn nhắc tới SSE. Đó là cách truyền đời trước, đã được Streamable HTTP thay thế.

## 4. Bằng chứng client gọi được server

### 4.1. MCP Inspector

Inspector là công cụ chính thức để thử MCP server. Cột phải của mỗi ảnh ghi lại từng tin nhắn client gửi tới server.

**Nối qua stdio.** Inspector tự chạy lệnh bật server:

![Kết nối stdio](anh/1-ket-noi-stdio.png)

**Gọi tool.** Gõ "dat phong" không dấu vẫn ra 3 issue. Cột phải có dòng `TOOLS/CALL search_issues` với trạng thái OK:

![Gọi search_issues](anh/2-goi-tool.png)

**Gọi mã không có thật.** Server trả lỗi kèm cách sửa:

![Lỗi có hướng dẫn](anh/3-loi-co-huong-dan.png)

**Đọc resource và lấy prompt:**

![Đọc resource](anh/4-doc-resource.png)

![Lấy prompt](anh/5-lay-prompt.png)

**Đổi sang Streamable HTTP.** Kết nối bằng địa chỉ, không còn lệnh bật server. Gọi lại tool vẫn ra đúng 3 issue ([ảnh kết quả](anh/6-goi-tool-qua-http.png)):

![Kết nối HTTP](anh/7-ket-noi-http.png)

### 4.2. Claude Code

Ở Inspector, tôi là người bấm nút. Ở Claude Code, **model tự chọn tool**. Trích từ [bản ghi đầy đủ](results/claude_code.txt), kết quả dài được rút gọn bằng "...":

```text
HỎI (stdio): Có lỗi nào đang mở liên quan tới đặt phòng không? Đọc chi tiết rồi tóm tắt giúp tôi.
  -> mcp__issues__search_issues {"query": "đặt phòng", "label": "bug", "limit": 20}
  <- {"total":3,"issues":[{"id":"TM-1", ...
  -> mcp__issues__get_issue {"issue_id": "TM-1"}
  -> mcp__issues__get_issue {"issue_id": "TM-5"}
TRẢ LỜI: Có 1 lỗi đặt phòng đang ở trạng thái mở (TM-1) và 1 lỗi đang được xử lý (TM-5) ...
```

| Lần chạy | Model đã làm |
|---|---|
| Hỏi lỗi đặt phòng, qua stdio | Tìm, rồi đọc chi tiết TM-1 và TM-5 |
| Cùng câu hỏi, qua HTTP | Như trên, tìm thêm từ "booking" và thấy TM-3 |
| Hỏi TM-99 (không có thật) | Nhận lỗi, tự gọi `search_issues`, báo không có và liệt kê issue hiện có |
| Người dùng gõ `/mcp__issues__triage_issue TM-1` | Nhận mẫu câu từ prompt, đọc issue, tìm issue liên quan, đề xuất test case |

Hai lần hỏi giống nhau nhưng số lần gọi tool khác nhau. Đó là do model chọn khác đi mỗi lần chạy, không phải do đường truyền: server trả cùng kết quả cho cùng tham số.

## 5. Tự kiểm tra

- [x] **Phân biệt được tools, resources và prompts:** [mục 2](#2-tools-resources-prompts). Tool do model chọn, resource do ứng dụng chọn, prompt do người dùng chọn. Server có đủ cả ba và đã gọi thử cả ba.
- [x] **Giải thích được khi nào dùng stdio, khi nào dùng Streamable HTTP:** [mục 3](#3-stdio-và-streamable-http). Cùng máy, một người dùng thì stdio; ở xa hoặc nhiều người dùng chung thì Streamable HTTP. Đã chạy cả hai.

## 6. Giới hạn

- Issue là dữ liệu giả lập trong file JSON, chưa nối GitHub Issues hay Jira.
- Bản HTTP chỉ nghe trên `127.0.0.1` và chưa có đăng nhập, nên chưa đưa lên mạng được.
- Nhãn "chỉ đọc" của tool là lời khai của server, không phải khóa chặn. Server này an toàn vì code thật sự không có lệnh ghi.
- Mỗi tình huống với Claude Code chỉ chạy một lần, đủ chứng minh gọi được, chưa đo được độ ổn định.
- Inspector nối bằng phiên bản giao thức cũ hơn (2025-11-25, nhãn "LEGACY" trong ảnh); client tự viết dùng bản 2026-07-28. Server phục vụ được cả hai.

## 7. Chạy lại

Các bước cài đặt và chạy nằm trong [README](README.md). Các file chính:

| File | Nội dung |
|---|---|
| [server.py](server.py) | MCP server |
| [issues.json](issues.json) | 10 issue giả lập |
| [client.py](client.py) | Client nhỏ, chạy qua stdio hoặc HTTP |
| [test_server.py](test_server.py) | 13 kiểm tra tự động, không cần AI |
| [.mcp.json](.mcp.json) | Khai báo server cho Claude Code |
| [results/](results/) | Kết quả chạy thật |
