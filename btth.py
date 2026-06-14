
import logging
from typing import Dict, List, Tuple

logging.basicConfig(
    filename="arena_tickets.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8",
)


def calculate_total_revenue(ticket_list: List[Dict]) -> float:
    total = 0.0
    for ticket in ticket_list:
        try:
            if ticket.get("status") == "Booked":
                total += float(ticket["price"])
        except (KeyError, ValueError, TypeError) as e:
            logging.error(f"Missing key or invalid price while calculating revenue: {e}")
            raise e
    return total


def display_tickets(tickets: List[Dict]) -> None:

    print("\n--- DANH SÁCH VÉ ---")
    if not tickets:
        print("Hiện chưa có vé nào trong hệ thống.")
        logging.info("User viewed ticket list.")
        return

    print("Mã Vé | Tên Khách Hàng  | Giá Vé  | Chỗ Ngồi | Trạng Thái")
    print("-" * 60)

    for ticket in tickets:
        try:
            tid = ticket["ticket_id"]
            name = ticket["buyer_name"]
            price = ticket["price"]
            status = ticket["status"]
            seat: Tuple[str, int] = ticket["seat"]

            seat_str = f"{seat[0]}-{seat[1]}"
            status_display = f"{status} [ĐÃ HỦY]" if status == "Cancelled" else status

            print(f"{tid:<5} | {name:<15} | {price:<7} | {seat_str:<8} | {status_display}")
        except KeyError as e:
            print("-" * 60)
            print("Lỗi: Một vé đang bị thiếu dữ liệu, vui lòng kiểm tra lại.")
            logging.error(f"Missing key while displaying ticket: {e}")
            return

    print("-" * 60)
    logging.info("User viewed ticket list.")


def book_ticket(tickets: List[Dict]) -> None:

    print("\n--- ĐẶT VÉ MỚI ---")
    ticket_id = input("Nhập mã vé: ").strip()

    for ticket in tickets:
        if ticket.get("ticket_id") == ticket_id:
            print(f"Lỗi: Mã vé {ticket_id} đã tồn tại.")
            logging.warning(f"Duplicate ticket ID entered: {ticket_id}")
            return

    buyer_name = input("Nhập tên khách hàng: ").strip()

    while True:
        try:
            price_input = input("Nhập giá vé: ").strip()
            price = float(price_input)
            if price <= 0:
                print("Giá vé phải lớn hơn 0. Vui lòng nhập lại.")
                continue
            break
        except ValueError:
            print("Giá vé phải là số. Vui lòng nhập lại.")
            logging.warning("Invalid price input while booking ticket")

    area = input("Nhập khu vực ghế: ").strip().upper()

    while True:
        try:
            seat_num_input = input("Nhập số ghế: ").strip()
            seat_num = int(seat_num_input)
            if seat_num <= 0:
                print("Số ghế phải lớn hơn 0. Vui lòng nhập lại.")
                continue
            break
        except ValueError:
            print("Số ghế phải là số nguyên. Vui lòng nhập lại.")

    new_ticket = {
        "ticket_id": ticket_id,
        "buyer_name": buyer_name,
        "price": price,
        "status": "Booked",
        "seat": (area, seat_num),
    }
    tickets.append(new_ticket)
    print(f"\nThành công: Đã đặt vé {ticket_id} cho khách hàng {buyer_name}.")
    logging.info(f"Booked new ticket {ticket_id} for {buyer_name}")


def change_seat(tickets: List[Dict]) -> None:

    print("\n--- ĐỔI CHỖ NGỒI ---")
    ticket_id = input("Nhập mã vé cần đổi chỗ: ").strip()

    target_ticket = None
    for ticket in tickets:
        if ticket.get("ticket_id") == ticket_id:
            target_ticket = ticket
            break

    if not target_ticket:
        print(f"Không tìm thấy vé mang mã {ticket_id}.")
        logging.warning(f"Change seat failed - Ticket {ticket_id} not found")
        return

    new_area = input("Nhập khu vực ghế mới: ").strip().upper()

    while True:
        try:
            new_seat_num_input = input("Nhập số ghế mới: ").strip()
            new_seat_num = int(new_seat_num_input)
            if new_seat_num <= 0:
                print("Số ghế phải lớn hơn 0. Vui lòng nhập lại.")
                continue
            break
        except ValueError:
            print("Số ghế phải là số nguyên. Vui lòng nhập lại.")

    target_ticket["seat"] = (new_area, new_seat_num)
    print(f"Thành công: Đã đổi chỗ vé {ticket_id} sang {new_area}-{new_seat_num}.")
    logging.info(f"Seat changed for ticket {ticket_id} to {new_area}-{new_seat_num}")


def cancel_ticket(tickets: List[Dict]) -> None:

    print("\n--- HỦY VÉ ---")
    ticket_id = input("Nhập mã vé cần hủy: ").strip()

    for ticket in tickets:
        if ticket.get("ticket_id") == ticket_id:
            if ticket["status"] == "Cancelled":
                print(f"Vé {ticket_id} đã ở trạng thái Cancelled trước đó.")
                return
            ticket["status"] = "Cancelled"
            print(f"Thành công: Vé {ticket_id} đã được hủy.")
            logging.warning(f"Ticket {ticket_id} has been cancelled.")
            return

    print(f"Không tìm thấy vé mang mã {ticket_id}.")
    logging.warning(f"Cancel ticket failed - Ticket {ticket_id} not found")


def display_revenue_report(tickets: List[Dict]) -> None:

    print("\n--- BÁO CÁO DOANH THU ---")
    booked_count = sum(1 for t in tickets if t.get("status") == "Booked")
    cancelled_count = sum(1 for t in tickets if t.get("status") == "Cancelled")

    try:
        total_revenue = calculate_total_revenue(tickets)
        print(f"Tổng số vé đã đặt: {booked_count}")
        print(f"Tổng số vé đã hủy: {cancelled_count}")
        print(f"Tổng doanh thu hợp lệ: {total_revenue:,}")
        logging.info(f"Revenue report generated. Total: {total_revenue}")
    except KeyError:
        print("Lỗi: Một vé đang bị thiếu dữ liệu doanh thu.")
        print("Tổng doanh thu hợp lệ: 0.0")


def main():
    ticket_db = [
        {"ticket_id": "T01", "buyer_name": "Nguyen Van A", "price": 500.0, "status": "Booked", "seat": ("A", 1)},
        {"ticket_id": "T02", "buyer_name": "Tran Thi B", "price": 300.0, "status": "Cancelled", "seat": ("B", 5)},
        {"ticket_id": "T03", "buyer_name": "Le Van C", "price": 500.0, "status": "Booked", "seat": ("A", 2)},
    ]

    while True:
        print("\n=== HỆ THỐNG QUẢN LÝ VÉ RIKKEI ESPORTS ===")
        print("1. Xem danh sách vé đã bán")
        print("2. Đặt vé mới")
        print("3. Đổi chỗ ngồi (Cập nhật vé)")
        print("4. Hủy vé")
        print("5. Báo cáo doanh thu")
        print("6. Thoát chương trình")
        print("========================================")

        choice = int(input("Chọn chức năng (1-6): "))

        match choice:
            case 1:
                display_tickets(ticket_db)
            case 2:
                book_ticket(ticket_db)
            case 3:
                change_seat(ticket_db)
            case 4:
                cancel_ticket(ticket_db)
            case 5:
                display_revenue_report(ticket_db)
            case 6:
                print("Cảm ơn bạn đã sử dụng hệ thống quản lý vé Rikkei Esports.")
                logging.info("Ticket management system closed.")
                break
            case _:
                print("Chức năng không hợp lệ. Vui lòng chọn lại từ 1 đến 6.")


if __name__ == "__main__":
    main()