import asyncio
import ccxt.async_support as ccxt
import time
from datetime import datetime
import config
from logger import ArbitrageLogger

from rich.console import Console
from rich.table import Table
from rich.live import Live

console = Console()
logger = ArbitrageLogger()

# Khống chế số lượng request để không bị dừng giữa chừng
limit_gate = asyncio.Semaphore(1)

monitor_data = {symbol: {
    "b_bid": 0, "b_ask": 0, "m_bid": 0, "m_ask": 0,
    "gross": 0, "net": 0, "dir": "---", "count": 0
} for symbol in config.SYMBOLS}

def make_table() -> Table:
    
    table = Table(title=f"ARBITRAGE MONITOR | {datetime.now().strftime('%H:%M:%S')}", 
                  header_style="bold cyan", border_style="blue")
    
    table.add_column("Cặp", justify="left", style="bold white")
    table.add_column("Bitget BID", justify="right")
    table.add_column("Bitget ASK", justify="right")
    table.add_column("MEXC BID", justify="right")
    table.add_column("MEXC ASK", justify="right")
    table.add_column("Spread Gộp", justify="right")
    table.add_column("Spread Ròng", justify="right")
    table.add_column("Hướng", justify="center")
    table.add_column("Cơ Hội", justify="right", style="yellow")

    for sym, d in monitor_data.items():
        net_style = "bold green" if d['net'] > 0 else "bright_black"
        table.add_row(
            sym.replace("/USDT", ""),
            f"{d['b_bid']:.4f}", f"{d['b_ask']:.4f}",
            f"{d['m_bid']:.4f}", f"{d['m_ask']:.4f}",
            f"{d['gross']*100:.4f}%",
            f"[{net_style}]{d['net']*100:.4f}%[/{net_style}]",
            str(d['dir']),
            str(d['count'])
        )
    return table

async def fetch_data(symbol, bitget, mexc):
    while True:
        try:
            async with limit_gate:
                res = await asyncio.gather(
                    bitget.fetch_order_book(symbol),
                    mexc.fetch_order_book(symbol),
                    return_exceptions=True
                )
            
            if any(isinstance(r, Exception) for r in res):
                await asyncio.sleep(1)
                continue

            b_ob, m_ob = res
            b_bid, b_ask = b_ob['bids'][0][0], b_ob['asks'][0][0]
            m_bid, m_ask = m_ob['bids'][0][0], m_ob['asks'][0][0]

            s1 = (m_bid - b_ask) / b_ask
            s2 = (b_bid - m_ask) / m_ask

            if s1 > s2:
                gross, direction = s1, "B -> M"
            else:
                gross, direction = s2, "M -> B"

            net = gross - config.FEE_EST
            
            monitor_data[symbol].update({
                "b_bid": b_bid, "b_ask": b_ask,
                "m_bid": m_bid, "m_ask": m_ask,
                "gross": gross, "net": net,
                "dir": direction if net > -0.05 else "Lỗ"
            })

            if net > config.MIN_SPREAD_NET:
                monitor_data[symbol]["count"] += 1
                logger.log_opportunity([datetime.now().isoformat(), symbol, direction, net])

            # Chạy chậm lại 1 giây cho mỗi cặp coin để không bị dừng
            await asyncio.sleep(1.0)
            
        except Exception:
            await asyncio.sleep(2)

async def main():
    bitget = ccxt.bitget({'enableRateLimit': True})
    mexc = ccxt.mexc({'enableRateLimit': True})

    # Khởi tạo các task lấy dữ liệu chạy ngầm
    for sym in config.SYMBOLS:
        asyncio.create_task(fetch_data(sym, bitget, mexc))

    # Vẽ bảng Live - Chỉ có 1 vòng lặp Live duy nhất ở đây
    with Live(make_table(), console=console, refresh_per_second=2) as live:
        while True:
            live.update(make_table())
            await asyncio.sleep(0.5)

if __name__ == "_main_":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        console.print("\n[bold red]🛑 Đã dừng.[/bold red]")