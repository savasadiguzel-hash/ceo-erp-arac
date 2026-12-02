"""UR-FR-01 Takip Kartı yazdırma öncesi seçim penceresi."""

from __future__ import annotations

from PyQt5.QtCore    import QDate
from PyQt5.QtWidgets import (
    QDialog, QFormLayout, QComboBox, QLineEdit, QPlainTextEdit,
    QDateEdit, QCheckBox, QDialogButtonBox, QLabel,
)

from logic.takip_karti import URETIM_TIPLERI, GIZLILIK


class TakipKartiDialog(QDialog):
    def __init__(self, parent=None, emir_sayisi: int = 1):
        super().__init__(parent)
        self.setWindowTitle("UR-FR-01 Üretim Takip Kartı")
        self.setMinimumWidth(460)
        form = QFormLayout(self)

        if emir_sayisi > 1:
            form.addRow(QLabel(f"<b>{emir_sayisi} emir</b> için aynı seçimler uygulanır."))

        self.tip = QComboBox()
        for kod, ad in URETIM_TIPLERI:
            self.tip.addItem(f"{kod} – {ad}", kod)
        self.tip.setCurrentIndex([k for k, _ in URETIM_TIPLERI].index("T"))
        form.addRow("Üretim Tipi:", self.tip)

        self.gizlilik = QComboBox()
        self.gizlilik.addItems(GIZLILIK)
        form.addRow("Gizlilik Derecesi:", self.gizlilik)

        self.bitis_degistir = QCheckBox("ERP'deki planlanan bitiş yerine bu tarihi yaz")
        self.bitis = QDateEdit(QDate.currentDate())
        self.bitis.setCalendarPopup(True)
        self.bitis.setDisplayFormat("dd.MM.yyyy")
        self.bitis.setEnabled(False)
        self.bitis_degistir.toggled.connect(self.bitis.setEnabled)
        form.addRow(self.bitis_degistir)
        form.addRow("Planlanan Bitiş:", self.bitis)

        self.proje = QLineEdit()
        self.proje.setPlaceholderText("Boş bırakılabilir")
        form.addRow("Proje Kodu / Adı:", self.proje)

        self.ozel = QPlainTextEdit()
        self.ozel.setPlaceholderText("Bölüm 9 – Özel gereksinimler / açıklama (isteğe bağlı)")
        self.ozel.setFixedHeight(80)
        form.addRow("Özel Gereksinim:", self.ozel)

        btn = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btn.button(QDialogButtonBox.Ok).setText("PDF Oluştur")
        btn.button(QDialogButtonBox.Cancel).setText("Vazgeç")
        btn.accepted.connect(self.accept)
        btn.rejected.connect(self.reject)
        form.addRow(btn)

    def secim(self) -> dict:
        return {
            "uretim_tipi": self.tip.currentData(),
            "gizlilik": self.gizlilik.currentText(),
            "bitis": self.bitis.date().toString("dd.MM.yyyy") if self.bitis_degistir.isChecked() else "",
            "proje": self.proje.text().strip(),
            "ozel": self.ozel.toPlainText().strip(),
        }
