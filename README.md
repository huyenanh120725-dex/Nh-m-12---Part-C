# 🚀 HỆ THỐNG GIAO DỊCH CHÊNH LỆCH GIÁ (ARBITRAGE BOT)

Dự án này là hệ thống giám sát và phát hiện cơ hội Arbitrage thời gian thực giữa hai sàn giao dịch tập trung (CEX) là **Bitget** và **MEXC**. Hệ thống đáp ứng đầy đủ các yêu cầu về tần suất dữ liệu, tính toán spread ròng và phân tích độ trễ (Latency)

## 🏗 1. Kiến trúc hệ thống
Hệ thống được thiết kế theo kiến trúc Module hóa để đảm bảo tính ổn định và khả năng mở rộng:
- **Data Ingestion Layer:** Kết nối Public API song song qua cơ chế Asyncio
- **Calculation Engine:** Xử lý logic tính toán spread và khấu trừ phí giao dịch tự động
- **Persistence Layer:** Hệ thống Logging tự động ghi nhận dữ liệu vào file CSV chuẩn 14 cột phục vụ hậu kiểm
- **Reactive UI:** Dashboard trên Terminal được render bằng thư viện `Rich`

---

## 📦 2. Mô tả các Module

### 🔹 Module 1: Market Data Ingestion
- **Chức năng:** Kết nối đồng thời API của Bitget và MEXC để lấy thông tin Orderbook (Best Bid/Ask).
- **Cặp tiền hỗ trợ:** BTC/USDT, ETH/USDT, SOL/USDT, ADA/USDT, DOT/USDT.
- **Tần suất:** Đảm bảo cập nhật ≥ 2 Hz (0.5s/snapshot)

### 🔹 Module 2: Real-time Spread Engine
- **Logic:** Tự động so khớp chéo giá Ask sàn này với Bid sàn kia để tìm mức chênh lệch cao nhất.
- **Phí giao dịch:** Khấu trừ phí ước tính (FEE_EST) ngay lập tức để tính toán **Spread Ròng (Net Spread)**.
- **Ngưỡng kích hoạt:** Chỉ phát tín hiệu khi Spread Ròng vượt ngưỡng quy định (VD: > 0.1%).

### 🔹 Module 3: Order Logger
- **Cơ chế:** Khi xuất hiện cơ hội có lãi, hệ thống tự động ghi 1 dòng dữ liệu vào file `arbitrage_log.csv`.
- **Schema (14 cột):** Ghi nhận đầy đủ: Timestamp, Pair, Ex_Buy, Price_Ask, Size_Buy, Ex_Sell, Price_Bid, Size_Sell, Spread_Gross, Fee_Est, Spread_Net, Notional_Simulated, Profit_Theoretical, Latency_ms.

### 🔹 Module 4: Latency & Analytics
- **Latency Measurement:** Đo lường thời gian từ lúc nhận dữ liệu (`ws_receive_ts`) đến khi ghi log hoàn tất (`log_written_ts`).
---

## 📊 3. Giao diện Giám sát (Dashboard)
Bảng điều khiển Live cung cấp các thông tin trực quan:
* **Giá Bid/Ask:** Cập nhật thời gian thực từ 2 sàn.
* **Spread Ròng:** 
---

## 🛠 3. Hướng dẫn cài đặt
1. Yêu cầu Python version 3.8 trở lên.
2. Cài đặt các thư viện phụ thuộc:
pip install ccxt asyncio pandas
pip install ccxt rich asyncio