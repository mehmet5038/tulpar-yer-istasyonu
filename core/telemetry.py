import csv
from PyQt5.QtWidgets import QTableWidgetItem


def setup_telemetry_table(table_widget, headers):
    """
    Telemetri tablosunu başlıklarla birlikte hazırlar.
    """
    table_widget.setColumnCount(len(headers))
    table_widget.setHorizontalHeaderLabels(headers)


def add_telemetry_row(table_widget, data_list):
    """
    Yeni bir telemetri satırını tabloya ekler.
    """
    row_position = table_widget.rowCount()
    table_widget.insertRow(row_position)
    for col_index, value in enumerate(data_list):
        table_widget.setItem(row_position, col_index, QTableWidgetItem(str(value)))


def append_to_csv(file_path, data_list):
    """
    Verilen listeyi belirtilen CSV dosyasına ekler.
    """
    with open(file_path, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(data_list)
