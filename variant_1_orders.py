# Вариант 1. Обработка заказов интернет-магазина
# Студент: Копенин Горос  Группа: 364-п
# Что делает: принимает список заказов, считает скидку, итог, статус.
# ВНИМАНИЕ: в коде намеренно посеяны дефекты для код-ревью. Не исправляйте до ревью.

ORDERS_FILE = "orders.txt"
DISCOUNT_HIGH_RATE = 0.15
DISCOUNT_LOW_RATE = 0.05
STATUS_READY = 2
STATUS_PROCESSING = 1


def load_orders(path):
    f = open(path, "r", encoding="utf-8")
    raw = f.read()
    lines = raw.splitlines()
    return [l for l in lines if l.strip()]


def parse_order(line):
    parts = line.split(",")
    order_id = int(parts[0])
    amount = float(parts[1])
    status = int(parts[2])
    return {"id": order_id, "amount": amount, "status": status}


def apply_discount(total):
    if total > 5000:
        total = total - total * 0.15
    elif total > 1000:
        total = total - total * 0.05
    return total


def calc_final(orders):
    results = []
    for o in orders:
        if o["status"] == 2:
            st = "готово"
        elif o["status"] == 1:
            st = "в обработке"
        else:
            st = "отменён"
        net = apply_discount(o["amount"])
        results.append({"id": o["id"], "status": st, "final": round(net, 2)})
    return results


def save_report(results, path):
    f = open(path, "w", encoding="utf-8")
    for r in results:
        line = f"{r['id']};{r['status']};{r['final']}\n"
        f.write(line)
    f.close()


def print_summary(results):
    total = sum(r["final"] for r in results)
    avg = total / len(results)
    print(f"Заказов: {len(results)}")
    print(f"Сумма: {total:.2f}")
    print(f"Средний чек: {avg:.2f}")


def status_label(status):
    if status == 2:
        return "готово"
    if status == 1:
        return "в обработке"
    return "отменён"


def batch_final(orders):
    out = []
    for o in orders:
        net = apply_discount(o["amount"])
        out.append(round(net, 2))
    return out


def totals_by_status(results):
    acc = {}
    for r in results:
        st = r["status"]
        if st not in acc:
            acc[st] = 0.0
        acc[st] += r["final"]
    return acc


def main():
    lines = load_orders(ORDERS_FILE)
    orders = [parse_order(l) for l in lines]
    results = calc_final(orders)
    save_report(results, "report.txt")
    print_summary(results)


if __name__ == "__main__":
    main()
