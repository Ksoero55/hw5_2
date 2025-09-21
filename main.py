import re
import csv
from pprint import pprint

# Читаем исходный файл
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

# 1. Приведение ФИО к трем отдельным полям (lastname, firstname, surname)
def fix_name_fields(contact):
    # Объединяем первые три поля в строку, разделяем по пробелам
    full_name = " ".join(contact[:3]).split()
    # Заполняем lastname, firstname, surname
    lastname = full_name[0] if len(full_name) > 0 else ''
    firstname = full_name[1] if len(full_name) > 1 else ''
    surname = full_name[2] if len(full_name) > 2 else ''
    # Остальные поля оставляем без изменений, начиная с 4-го элемента
    rest = contact[3:]
    # Возвращаем обновленную запись с 7 полями
    return [lastname, firstname, surname] + rest

contacts_list_fixed_names = [fix_name_fields(contact) for contact in contacts_list]

# 2. Приведение телефонов к единому формату
phone_pattern = re.compile(
    r"(\+7|8)?\s*\(?(\d{3})\)?[\s-]*"
    r"(\d{3})[\s-]*"
    r"(\d{2})[\s-]*"
    r"(\d{2})"
    r"(?:\s*\(?(доб\.?)\s*(\d+)\)?)?"
)

def fix_phone(phone):
    match = phone_pattern.search(phone)
    if not match:
        return phone  # если не совпало, возвращаем как есть
    ext = ''
    if match.group(6) and match.group(7):
        ext = f" доб.{match.group(7)}"
    return f"+7({match.group(2)}){match.group(3)}-{match.group(4)}-{match.group(5)}{ext}"

# Применяем к каждому контакту
for contact in contacts_list_fixed_names:
    contact[5] = fix_phone(contact[5])

# 3. Объединение дубликатов по Фамилии и Имени
contacts_dict = {}

for contact in contacts_list_fixed_names:
    key = (contact[0], contact[1])  # lastname, firstname
    if key not in contacts_dict:
        contacts_dict[key] = contact
    else:
        existing = contacts_dict[key]
        # Объединяем данные: если в существующей записи поле пустое, берем из новой
        for i in range(2, len(contact)):
            if existing[i] == '' and contact[i] != '':
                existing[i] = contact[i]

# Итоговый список контактов
contacts_list_cleaned = list(contacts_dict.values())

# Записываем в новый CSV файл
with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(contacts_list_cleaned)

# Вывод для проверки результата
pprint(contacts_list_cleaned)
