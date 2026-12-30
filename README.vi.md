# ffresonance-lsfg-nvn

Sinh khung **LSFG x2** cho **Final Fantasy Resonance**, một game Switch gốc, trên Nintendo Switch đời đầu.

Tác giả: **Ninh Trần** · [English](README.md)

> Đây là mã nguồn để tham khảo, chưa phải bản cài sẵn. Chưa thử dựng lại từ kho này.

## Vì sao khó

Các bản port có mã nguồn nên chèn thẳng LSFG vào được. Game gốc thì không: nó vẽ bằng NVN, thư viện đồ hoạ kín của Nintendo, không có mã nguồn và không có tài liệu công khai. Phải móc vào lúc game đang chạy và tự tìm ra định dạng shader.

LSFG chạy trong game này từ ngày **21/12/2026**. Tới lúc đó chúng tôi chưa thấy ai làm cho chính game này. Bản thử công khai đầu tiên của leaven_nx, công cụ LSFG cho game NVN nói chung, ra ngày 30/12/2026.

## Kết quả, không ép xung

| Chỗ đo | Trước | Sau |
|---|---|---|
| Màn tiêu đề, fps hiển thị | 30 | **60** (30 thật + 30 sinh) |
| Trong game, fps hiển thị | 30 | **48** (24 thật + 24 sinh) |

Trong game GPU đã gần đầy nên khung thật tụt từ 30 xuống 24. Đây là lần đo đầu trong game, trước vài bản sửa sau đó; giảm tải GPU là việc còn lại.

## Đã giải quyết

- Tự viết bộ giải mã lệnh shader để hiểu định dạng NVN.
- Chuyển shader LSFG sang cách nạp ảnh mà NVN dùng.
- Hết sọc và nhiễu: địa chỉ bảng dữ liệu phải căn đúng 256 byte, bộ nhớ dùng chung của shader phải khai báo đủ.
- Hết chớp hình: game tự vẽ luân phiên hai ảnh cửa sổ, nên phải đổi sang ba ảnh trước khi chen khung sinh.
- Status Monitor hiện cả fps thật lẫn fps hiển thị.

## Dùng

Đây là mã nghiên cứu, chưa phải gói cài sẵn. Cần [SaltyNX](https://github.com/masagrator/SaltyNX) 2.1.4, `Lossless.dll` và bản game của riêng bạn. Đường dẫn trong script phải sửa tay.

**Không có file game, shader của game hay `Lossless.dll`.**

## Ghi công

- [SaltyNX](https://github.com/masagrator/SaltyNX) của masagrator: nền để móc vào game.
- LSFG là công nghệ của Lossless Scaling (THS). Chuỗi sinh khung dựa trên lsfg-vk và lsfg-deko3d (GPL-3.0).

## Giấy phép

Copyright (C) 2026 Ninh Trần, cho phần mã của dự án này. GPL-3.0-or-later.

## Bản quyền và miễn trừ trách nhiệm

- Phần mã do dự án này viết thuộc bản quyền của Ninh Trần. **Ai dùng lại phần mã này đều phải ghi danh "Ninh Trần" kèm link https://github.com/galasat1/ffresonance-lsfg-nvn**, giữ tệp [NOTICE](NOTICE) và tuân theo GPL-3.0 (điều khoản bổ sung theo mục 7b).
- Tên game, hình ảnh, âm thanh, nội dung và nhãn hiệu thuộc về chủ sở hữu tương ứng. Dự án không liên kết và không được bảo trợ bởi các hãng game, Nintendo hay Lossless Scaling.
- Kho này không cung cấp game và không ủng hộ vi phạm bản quyền. Chỉ dùng với bản game bạn sở hữu hợp pháp, và tự kiểm tra luật nơi bạn sống.
- Mã được cung cấp nguyên trạng, **không có bất kỳ bảo hành nào**. Chạy homebrew hoặc ép xung có thể gây treo máy, mất dữ liệu, hỏng máy hoặc bị khoá tài khoản. Bạn tự chịu rủi ro; trong phạm vi luật cho phép, tác giả không chịu trách nhiệm về thiệt hại phát sinh.
- Nếu bạn là chủ bản quyền và thấy nội dung cần gỡ, hãy mở Issue để được xem xét.
