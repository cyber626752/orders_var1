# Вариант 1. Обработка заказов интернет-магазина
# Что делает: принимает список заказов, считает скидку, итог и статус.

ORDERS_FILE = "orders.txt"
REPORT_FILE = "report.txt"

# Пороги и ставки скидок: уточнить источник у автора модуля
DISCOUNT_HIGH_THRESHOLD = 5000
DISCOUNT_LOW_THRESHOLD = 1000
DISCOUNT_HIGH_RATE = 0.15
DISCOUNT_LOW_RATE = 0.05

# Коды статусов заказа: уточнить остальные коды у автора модуля
STATUS_READY = 2
STATUS_PROCESSING = 1
EXPECTED_FIELDS_COUNT = 3


def load_orders(path):
    with open(path, encoding="utf-8") as file:
        lines = file.read().splitlines()
    return [line for line in lines if line.strip()]


def parse_order(line):
    parts = line.split(",")
    if len(parts) != EXPECTED_FIELDS_COUNT:
        raise ValueError("Ожидаются три поля через запятую")
    order_id = int(parts[0])
    amount = float(parts[1])
    status = int(parts[2])
    return {"id": order_id, "amount": amount, "status": status}


def apply_discount(order_amount):
    if order_amount > DISCOUNT_HIGH_THRESHOLD:
        return order_amount * (1 - DISCOUNT_HIGH_RATE)
    if order_amount > DISCOUNT_LOW_THRESHOLD:
        return order_amount * (1 - DISCOUNT_LOW_RATE)
    return order_amount


def status_label(status):
    if status == STATUS_READY:
        return "готово"
    if status == STATUS_PROCESSING:
        return "в обработке"
    return "отменён"


def calc_final(orders):
    results = []
    for order in orders:
        net = round(apply_discount(order["amount"]), 2)
        status = status_label(order["status"])
        results.append({"id": order["id"], "status": status, "final": net})
    return results


def save_report(results, path):
    with open(path, "w", encoding="utf-8") as file:
        for record in results:
            line = f"{record['id']};{record['status']};{record['final']}\n"
            file.write(line)


def print_summary(results):
    if not results:
        print("Нет заказов для расчёта сводки.")
        return
    total_sum = sum(record["final"] for record in results)
    avg = total_sum / len(results)
    print(f"Заказов: {len(results)}")
    print(f"Сумма: {total_sum:.2f}")
    print(f"Средний чек: {avg:.2f}")


def load_all_orders(path):
    lines = load_orders(path)
    return [parse_order(line) for line in lines]


def main():
    try:
        orders = load_all_orders(ORDERS_FILE)
    except (FileNotFoundError, ValueError):
        print("Ошибка: файл заказов не найден или содержит неверные данные.")
        return
    results = calc_final(orders)
    save_report(results, REPORT_FILE)
    print_summary(results)


if __name__ == "__main__":
    main()
