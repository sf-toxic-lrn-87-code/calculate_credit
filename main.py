import streamlit as st
import pandas as pd


def calculate_credit():
    st.set_page_config(page_title="Кредитный калькулятор", page_icon="🏦", layout="wide")
    st.title("🏦 Кредитный калькулятор")

    # 1. Ввод данных (используем st.number_input для чисел)
    col1, col2 = st.columns(2)
    with col1:
        amount = st.number_input("Сумма кредита (руб.)", min_value=10000, value=100000, step=1000)
        rate = st.number_input("Процентная ставка (% годовых)", min_value=0.0, value=15.0, step=0.1)
    with col2:
        term = st.number_input("Срок кредита (месяцев)", min_value=1, value=12, step=1)
        # 2. Выбор типа платежа (используем st.selectbox)
        payment_type = st.selectbox("Тип платежа", ["Аннуитетный", "Дифференцированный"])

    monthly_rate = rate / 100 / 12
    current_balance = float(amount)

    # 3. Инициализация отдельных массивов для сбора данных (по рекомендации)
    months = []
    start_balances = []
    payments = []
    interests = []
    debts = []
    end_balances = []

    if payment_type == "Аннуитетный":
        # Расчет аннуитетного платежа с защитой от 0%
        if monthly_rate == 0:
            monthly_payment = amount / term
        else:
            monthly_payment = amount * (monthly_rate * (1 + monthly_rate) ** term) / ((1 + monthly_rate) ** term - 1)

        for i in range(1, term + 1):
            percent_part = current_balance * monthly_rate
            debt_part = monthly_payment - percent_part
            balance_end = current_balance - debt_part

            # Коррекция последнего месяца
            if i == term or balance_end < 0:
                debt_part = current_balance
                monthly_payment = debt_part + percent_part
                balance_end = 0.0

            # Заполнение массивов
            months.append(i)
            start_balances.append(round(current_balance, 2))
            payments.append(round(monthly_payment, 2))
            interests.append(round(percent_part, 2))
            debts.append(round(debt_part, 2))
            end_balances.append(round(balance_end, 2))

            current_balance = balance_end

    else:  # Дифференцированный
        fixed_debt_part = amount / term

        for i in range(1, term + 1):
            percent_part = current_balance * monthly_rate
            current_payment = fixed_debt_part + percent_part
            balance_end = current_balance - fixed_debt_part

            if i == term or balance_end < 0:
                balance_end = 0.0

            # Заполнение массивов
            months.append(i)
            start_balances.append(round(current_balance, 2))
            payments.append(round(current_payment, 2))
            interests.append(round(percent_part, 2))
            debts.append(round(fixed_debt_part, 2))
            end_balances.append(round(balance_end, 2))

            current_balance = balance_end

    # 4. Создание словаря из массивов (по рекомендации)
    data_dict = {
        "месяц": months,
        "остаток долга": start_balances,
        "ежемесячный платеж": payments,
        "остаток часть": interests,
        "долговая часть": debts,
        "остаток на конец периода": end_balances
    }

    # 5. Создание таблицы с помощью pd.DataFrame.from_dict() (по рекомендации)
    df = pd.DataFrame.from_dict(data_dict)
    df.set_index("месяц", inplace=True)

    # Вывод итогов
    total_paid = sum(payments)
    total_overpayment = total_paid - amount

    st.subheader("Итоги по кредиту")
    m_col1, m_col2, m_col3 = st.columns(3)

    if payment_type == "Аннуитетный":
        m_col1.metric("Ежемесячный платеж", f"{payments[0]:,.2f} руб.")
    else:
        m_col1.metric("Платеж (от / до)", f"{max(payments):,.2f} / {min(payments):,.2f} руб.")

    m_col2.metric("Общая сумма выплат", f"{total_paid:,.2f} руб.")
    m_col3.metric("Переплата (проценты)", f"{total_overpayment:,.2f} руб.", delta=f"{total_overpayment:,.2f} руб.",
                  delta_color="inverse")

    # Отображение графика платежей
    st.subheader("График платежей")
    st.dataframe(df.style.format("{:,.2f}"), use_container_width=True)


if __name__ == "__main__":
    calculate_credit()