import html
import os
import webbrowser
from tkinter import messagebox, ttk
import customtkinter as ctk

from demo_program import PasienUmum, PasienBPJS, PasienAsuransi
from db_klinik import DatabaseKlinik


def buat_nota_html(pasien, no_nota=None, status="LUNAS"):
    subtotal = pasien.get_biaya_tindakan() + pasien.get_biaya_obat()
    total_bayar = pasien.hitung_tagihan()
    potongan = subtotal - total_bayar

    kode_nota = DatabaseKlinik.format_no_nota(no_nota) if no_nota is not None else "-"
    status_str = str(status).upper()
    status_color = "#0d9488" if status_str == "LUNAS" else "#f43f5e"

    id_pasien = html.escape(str(pasien.get_id_pasien()))
    nama_pasien = html.escape(str(pasien.get_nama()))

    if isinstance(pasien, PasienUmum):
        tipe_str = "Pasien Umum"
        ket_str = "Membayar 100% biaya tindakan & obat"
        diskon_str = "Rp 0"
    elif isinstance(pasien, PasienBPJS):
        tipe_str = "Pasien BPJS"
        ket_str = "Biaya obat dikover penuh oleh BPJS"
        diskon_str = f"Rp {pasien.get_biaya_obat():,.0f}"
    elif isinstance(pasien, PasienAsuransi):
        tipe_str = "Pasien Asuransi"
        ket_str = "Diskon Klaim Polis Asuransi"
        diskon_str = f"Rp {potongan:,.0f}"

    html_content = f"""<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nota Pembayaran | Klinik Kelompok 7</title>
    <style>
        :root {{
            --ink: #1e293b;
            --muted: #64748b;
            --teal: #0d9488;
            --teal-dark: #0f766e;
            --teal-light: #f0fdfa;
            --teal-border: #ccfbf1;
            --line: #e2e8f0;
            --red: #f43f5e;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            min-height: 100vh;
            padding: 40px 15px;
            display: grid;
            place-items: center;
            color: var(--ink);
            background-color: #f8fafc;
            background-image: 
                radial-gradient(at 10% 10%, rgba(13, 148, 136, 0.08) 0px, transparent 50%),
                radial-gradient(at 90% 90%, rgba(20, 184, 166, 0.06) 0px, transparent 50%);
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
        }}
        .card {{
            position: relative;
            width: 100%;
            max-width: 460px;
            padding: 32px;
            border-radius: 20px;
            background: #ffffff;
            border: 1px solid rgba(226, 232, 240, 0.8);
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.05), 0 8px 10px -6px rgba(0, 0, 0, 0.01);
        }}
        .clinic-heading {{ display: flex; align-items: center; gap: 14px; margin-bottom: 24px; }}
        .clinic-mark {{
            flex: 0 0 46px;
            width: 46px;
            height: 46px;
            display: grid;
            place-items: center;
            border-radius: 14px;
            background: var(--teal-light);
            color: var(--teal);
            border: 1px solid var(--teal-border);
        }}
        .clinic-mark svg {{ width: 26px; height: 26px; }}
        .clinic-name {{ margin: 0; font-size: 18px; font-weight: 700; color: #0f172a; letter-spacing: -0.3px; }}
        .clinic-address {{ margin: 3px 0 0; color: var(--muted); font-size: 12px; }}
        .receipt-title {{
            margin: 0 0 24px;
            padding: 16px 18px;
            border-radius: 14px;
            background: var(--teal-light);
            border: 1px solid var(--teal-border);
        }}
        .receipt-title span {{ display: block; color: var(--teal); font-size: 11px; font-weight: 800; letter-spacing: 1.2px; text-transform: uppercase; }}
        .receipt-title strong {{ display: block; margin-top: 4px; font-size: 15px; font-weight: 700; color: #0f172a; }}
        .section-label {{
            margin: 20px 0 10px;
            color: #94a3b8;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 1px;
            text-transform: uppercase;
        }}
        table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
        td {{ padding: 8px 0; vertical-align: middle; }}
        td:first-child {{ color: var(--muted); }}
        td.right {{ padding-left: 12px; color: var(--ink); text-align: right; font-weight: 600; }}
        tr + tr td {{ border-top: 1px solid var(--line); }}
        .subtotal td {{ padding-top: 10px; color: var(--ink); font-weight: 700; }}
        .discount {{ color: var(--red) !important; }}
        .total-box {{
            margin-top: 22px;
            padding: 16px 20px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            border-radius: 14px;
            background: var(--teal-light);
            border: 1px solid var(--teal-border);
        }}
        .total-box span {{ color: var(--teal-dark); font-size: 13px; font-weight: 800; letter-spacing: 0.8px; }}
        .total-box strong {{ color: var(--teal-dark); font-size: 19px; font-weight: 800; white-space: nowrap; }}
        .thank-you {{ margin: 24px 0 0; color: #94a3b8; font-size: 12px; line-height: 1.5; text-align: center; }}
        .actions {{ display: flex; gap: 12px; margin-top: 22px; }}
        .actions button {{
            flex: 1;
            padding: 12px 14px;
            border-radius: 12px;
            cursor: pointer;
            font: inherit;
            font-size: 13px;
            font-weight: 600;
            transition: all 0.2s ease;
        }}
        .print-button {{
            background: var(--teal);
            border: none;
            color: white;
            box-shadow: 0 4px 12px rgba(13, 148, 136, 0.25);
        }}
        .print-button:hover {{ background: var(--teal-dark); }}
        .download-button {{
            border: 1px solid #cbd5e1;
            background: #ffffff;
            color: var(--teal-dark);
        }}
        .download-button:hover {{ background: #f8fafc; border-color: #94a3b8; }}
        .download-status {{ min-height: 18px; margin: 10px 0 0; color: var(--muted); font-size: 11px; text-align: center; }}
        @media (max-width: 520px) {{
            body {{ padding: 20px 10px; }}
            .card {{ padding: 24px 18px; border-radius: 16px; }}
        }}
        @media print {{
            @page {{ margin: 10mm; }}
            body {{ min-height: auto; padding: 0; background: white; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
            .card {{ width: 100%; max-width: 460px; margin: 0 auto; border: 1px solid var(--line); box-shadow: none; }}
            .actions, .download-status {{ display: none !important; }}
        }}
    </style>
</head>
<body>
    <main class="card" id="receipt">
        <header class="clinic-heading">
            <div class="clinic-mark" aria-hidden="true">
                <svg viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M8 5v7a6 6 0 0 0 12 0V5M8 5H6v3m14-3h2v3M14 18v1a7 7 0 0 0 14 0v-3" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
                    <circle cx="26" cy="14" r="2" fill="currentColor"/>
                </svg>
            </div>
            <div>
                <h1 class="clinic-name">Klinik Kelompok 7</h1>
                <p class="clinic-address">Jl. Sipelem, Kampus UBSI Tegal</p>
            </div>
        </header>
        <h2 class="receipt-title">
            <span>BUKTI PEMBAYARAN</span>
            <strong>Terima kasih atas kepercayaan Anda</strong>
        </h2>
        <h3 class="section-label">Informasi pasien</h3>
        <table class="patient-table">
            <tbody>
                <tr><td>No. Nota</td><td class="right">{html.escape(kode_nota)}</td></tr>
                <tr><td>ID Pasien</td><td class="right">{id_pasien}</td></tr>
                <tr><td>Nama Pasien</td><td class="right">{nama_pasien}</td></tr>
                <tr><td>Kategori</td><td class="right">{html.escape(tipe_str)}</td></tr>
                <tr><td>Status</td><td class="right" style="color: {status_color};">{html.escape(status_str)}</td></tr>
            </tbody>
        </table>
        <h3 class="section-label">Rincian pembayaran</h3>
        <table class="payment-table">
            <tbody>
                <tr><td>Biaya Tindakan Medis</td><td class="right">Rp {pasien.get_biaya_tindakan():,.0f}</td></tr>
                <tr><td>Biaya Obat-obatan</td><td class="right">Rp {pasien.get_biaya_obat():,.0f}</td></tr>
                <tr class="subtotal"><td>Subtotal</td><td class="right">Rp {subtotal:,.0f}</td></tr>
                <tr><td>{html.escape(ket_str)}</td><td class="right discount">- {diskon_str}</td></tr>
            </tbody>
        </table>
        <div class="total-box">
            <span>TOTAL BAYAR</span>
            <strong>Rp {total_bayar:,.0f}</strong>
        </div>
        <p class="thank-you">Semoga lekas sehat. Terima kasih telah berobat di Klinik Kelompok 7.</p>
        <div class="actions" aria-label="Aksi struk">
            <button class="print-button" type="button" onclick="window.print()">Cetak / Simpan PDF</button>
            <button class="download-button" type="button" onclick="downloadReceipt()">Unduh JPG</button>
        </div>
        <p class="download-status" role="status" aria-live="polite"></p>
    </main>
    <script>
        async function downloadReceipt() {{
            const status = document.querySelector(".download-status");
            let imageUrl;
            try {{
                const text = selector => document.querySelector(selector).textContent.trim();
                const patientRows = [...document.querySelectorAll(".patient-table tr")];
                const paymentRows = [...document.querySelectorAll(".payment-table tr")];
                const data = {{
                    clinic: text(".clinic-name"),
                    address: text(".clinic-address"),
                    title: text(".receipt-title span"),
                    subtitle: text(".receipt-title strong"),
                    patientHeading: "INFORMASI PASIEN",
                    patient: patientRows.map(row => [...row.cells].map(cell => cell.textContent.trim())),
                    paymentHeading: "RINCIAN PEMBAYARAN",
                    payment: paymentRows.map(row => [...row.cells].map(cell => cell.textContent.trim())),
                    totalLabel: text(".total-box span"),
                    total: text(".total-box strong"),
                    thankYou: text(".thank-you")
                }};
                const escapeXml = value => String(value).replace(/[&<>"']/g, char => ({{
                    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&apos;"
                }})[char]);
                const line = (value, x, y, options = {{}}) =>
                    `<text x="${{x}}" y="${{y}}" fill="${{options.color || "#17323b"}}" font-family="Segoe UI, Arial, sans-serif" font-size="${{options.size || 13}}" font-weight="${{options.weight || 400}}" text-anchor="${{options.anchor || "start"}}" letter-spacing="${{options.spacing || 0}}">${{escapeXml(value)}}</text>`;
                const parts = [
                    '<svg xmlns="http://www.w3.org/2000/svg" width="940" height="1320" viewBox="0 0 470 660">',
                    '<defs><radialGradient id="glow"><stop stop-color="#69cfb1" stop-opacity=".24"/><stop offset="1" stop-color="#69cfb1" stop-opacity="0"/></radialGradient></defs>',
                    '<rect width="470" height="660" rx="24" fill="#ffffff"/>',
                    '<ellipse cx="420" cy="24" rx="130" ry="118" fill="url(#glow)"/>',
                    '<rect x="34" y="34" width="52" height="52" rx="17" fill="#e1f5ee" stroke="#d4ebe4"/>',
                    '<g transform="translate(46 46)" fill="none" stroke="#087f82" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M8 5v7a6 6 0 0 0 12 0V5M8 5H6v3m14-3h2v3M14 18v1a7 7 0 0 0 14 0v-3"/><circle cx="26" cy="14" r="2" fill="#087f82" stroke="none"/></g>',
                    line(data.clinic, 100, 57, {{ size: 19, weight: 750 }}),
                    line(data.address, 100, 77, {{ size: 12, color: "#6f858b" }}),
                    '<rect x="34" y="108" width="402" height="66" rx="16" fill="#eaf8f3" stroke="#e1efeb"/>',
                    line(data.title, 52, 134, {{ size: 10, weight: 800, color: "#087f82", spacing: 1.8 }}),
                    line(data.subtitle, 52, 158, {{ size: 16, weight: 700 }}),
                    line(data.patientHeading, 34, 207, {{ size: 10, weight: 800, color: "#6f858b", spacing: 1.4 }})
                ];
                let y = 235;
                for (const [label, value] of data.patient) {{
                    parts.push(line(label, 34, y, {{ color: "#6f858b" }}));
                    parts.push(line(value, 436, y, {{ anchor: "end" }}));
                    y += 34;
                }}
                y += 8;
                parts.push(line(data.paymentHeading, 34, y, {{ size: 10, weight: 800, color: "#6f858b", spacing: 1.4 }}));
                y += 28;
                for (const [index, [label, value]] of data.payment.entries()) {{
                    const isSubtotal = index === 2;
                    const isDiscount = index === 3;
                    parts.push(line(label, 34, y, {{ color: isSubtotal ? "#17323b" : "#6f858b", weight: isSubtotal ? 700 : 400, size: 12 }}));
                    parts.push(line(value, 436, y, {{ anchor: "end", color: isDiscount ? "#d45e4b" : "#17323b", weight: isSubtotal ? 700 : 400, size: 12 }}));
                    y += isSubtotal ? 38 : 32;
                }}
                y += 2;
                parts.push(`<rect x="34" y="${{y}}" width="402" height="58" rx="16" fill="#eaf5f3" stroke="#dcebe8"/>`);
                parts.push(line(data.totalLabel, 52, y + 35, {{ size: 14, weight: 800, color: "#087f82", spacing: 1.2 }}));
                parts.push(line(data.total, 418, y + 36, {{ size: 19, weight: 750, color: "#087f82", anchor: "end" }}));
                y += 91;
                parts.push(line(data.thankYou, 235, y, {{ size: 11, color: "#6f858b", anchor: "middle" }}));
                parts[0] = `<svg xmlns="http://www.w3.org/2000/svg" width="940" height="${{(y + 28) * 2}}" viewBox="0 0 470 ${{y + 28}}">`;
                parts.push("</svg>");

                const svgBlob = new Blob(parts, {{ type: "image/svg+xml;charset=utf-8" }});
                imageUrl = URL.createObjectURL(svgBlob);
                const image = new Image();
                image.src = imageUrl;
                await image.decode();

                const canvas = document.createElement("canvas");
                canvas.width = image.naturalWidth;
                canvas.height = image.naturalHeight;
                const context = canvas.getContext("2d");
                if (!context) throw new Error("Tidak dapat membuat gambar struk.");
                context.fillStyle = "#ffffff";
                context.fillRect(0, 0, canvas.width, canvas.height);
                context.drawImage(image, 0, 0);

                const jpg = await new Promise((resolve, reject) => {{
                    canvas.toBlob(file => file ? resolve(file) : reject(new Error("Gambar struk gagal dibuat.")), "image/jpeg", .95);
                }});
                const receiptCode = document.querySelector(".patient-table tr td.right").textContent.trim().replace(/[^a-zA-Z0-9_-]/g, "_");
                const link = document.createElement("a");
                link.href = URL.createObjectURL(jpg);
                link.download = `struk-klinik-${{receiptCode}}.jpg`;
                document.body.appendChild(link);
                link.click();
                link.remove();
                status.textContent = "Struk berhasil diunduh sebagai gambar JPG.";
                window.setTimeout(() => URL.revokeObjectURL(link.href), 1000);
            }} catch (error) {{
                console.error("Gagal mengunduh struk sebagai JPG.", error);
                status.textContent = "Gagal membuat gambar struk. Silakan coba tombol cetak.";
            }} finally {{
                if (imageUrl) URL.revokeObjectURL(imageUrl);
            }}
        }}
    </script>
</body>
</html>
"""
    filename = "nota_pembayaran.html"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)

    webbrowser.open("file://" + os.path.realpath(filename))


ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")


class AppKlinik(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.FONT_MAIN = "Arial"
        self.db = DatabaseKlinik()
        self.user_aktif = None
        self.admin_aktif = None
        self.nota_aktif = None
        self._map_pasien_admin = {}
        self.selected_id_pasien_admin = None

        self.title("Sistem Tagihan Klinik — Kelompok 7")
        self.geometry("920x640")
        self.minsize(840, 600)
        self.resizable(True, True)
        self.configure(fg_color="#f8fafc")

        self._setup_treeview_style()

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)

        self.tampilkan_login()

    def _setup_treeview_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Klinik.Treeview",
            background="#ffffff",
            foreground="#1e293b",
            rowheight=28,
            fieldbackground="#ffffff",
            borderwidth=0,
            font=(self.FONT_MAIN, 10)
        )
        style.configure(
            "Klinik.Treeview.Heading",
            background="#f0fdfa",
            foreground="#0f766e",
            relief="flat",
            borderwidth=1,
            font=(self.FONT_MAIN, 10, "bold")
        )
        style.map(
            "Klinik.Treeview.Heading",
            background=[("active", "#ccfbf1")]
        )
        style.map(
            "Klinik.Treeview",
            background=[("selected", "#ccfbf1")],
            foreground=[("selected", "#0f766e")]
        )

    def _clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def _set_entry_readonly(self, entry, text):
        entry.configure(state="normal")
        entry.delete(0, "end")
        entry.insert(0, str(text))
        entry.configure(state="disabled")

    def _buat_objek_pasien_dari_nota(self, nota):
        id_p = nota["id_pasien"]
        nama = nota["nama_pasien"]
        jenis = nota["jenis_pasien"]
        no_kartu = nota.get("no_kartu") or "-"
        tindakan = float(nota["biaya_tindakan"])
        obat = float(nota["biaya_obat"])

        if jenis == "Pasien BPJS":
            return PasienBPJS(id_p, nama, tindakan, obat, no_kartu)
        if jenis == "Pasien Asuransi":
            return PasienAsuransi(id_p, nama, tindakan, obat, no_kartu, 20.0)
        return PasienUmum(id_p, nama, tindakan, obat)

    def _buat_input(self, parent, label_text, placeholder, locked=False, height=34):
        lbl = ctk.CTkLabel(
            parent,
            text=label_text,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#1e293b"
        )
        lbl.pack(anchor="w", pady=(3, 2))

        entry = ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12),
            fg_color="#eef2f6" if locked else "#f8fafc",
            border_color="#cbd5e1",
            text_color="#334155" if locked else "#1e293b",
            placeholder_text_color="#94a3b8",
            corner_radius=10,
            height=height
        )
        entry.pack(pady=(0, 6), fill="x")
        return entry

    def _buat_area_tengah(self, lebar_kartu=760):
        """Memusatkan kartu form dengan lebar proporsional & tinggi otomatis (tidak melar saat maximize)."""
        wrapper = ctk.CTkFrame(self.container, fg_color="transparent")
        wrapper.pack(fill="both", expand=True)

        wrapper.grid_columnconfigure(0, weight=1, minsize=20)
        wrapper.grid_columnconfigure(1, weight=0, minsize=lebar_kartu)
        wrapper.grid_columnconfigure(2, weight=1, minsize=20)
        wrapper.grid_rowconfigure(0, weight=1)
        wrapper.grid_rowconfigure(1, weight=0)
        wrapper.grid_rowconfigure(2, weight=1)

        card = ctk.CTkFrame(
            wrapper,
            corner_radius=20,
            fg_color="#ffffff",
            border_width=1,
            border_color="#e2e8f0"
        )
        card.grid(row=1, column=1, sticky="ew", pady=20)
        return card

    def _buat_header(self, mode="login"):
        """Header bar penuh selebar jendela dengan garis pemisah tipis di bawah."""
        header_bar = ctk.CTkFrame(self.container, fg_color="#ffffff", corner_radius=0)
        header_bar.pack(fill="x", side="top")

        frame_header = ctk.CTkFrame(header_bar, fg_color="transparent")
        frame_header.pack(padx=24, pady=12, fill="x")

        ctk.CTkLabel(
            frame_header,
            text="🩺",
            font=ctk.CTkFont(size=22),
            width=46,
            height=46,
            fg_color="#f0fdfa",
            text_color="#0d9488",
            corner_radius=14
        ).pack(side="left", padx=(0, 12))

        frame_header_text = ctk.CTkFrame(frame_header, fg_color="transparent")
        frame_header_text.pack(side="left", fill="both", expand=True)

        ctk.CTkLabel(
            frame_header_text,
            text="Klinik Kelompok 7",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=18, weight="bold"),
            text_color="#0f172a"
        ).pack(anchor="w")

        ctk.CTkLabel(
            frame_header_text,
            text="Jl. Sipelem, Kampus UBSI Tegal",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12),
            text_color="#64748b"
        ).pack(anchor="w")

        if mode == "login":
            ctk.CTkButton(
                frame_header,
                text="Login Admin",
                width=112,
                height=34,
                command=self.tampilkan_login_admin,
                fg_color="#f0fdfa",
                hover_color="#ccfbf1",
                text_color="#0f766e",
                border_width=1,
                border_color="#99f6e4",
                corner_radius=10,
                font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold")
            ).pack(side="right")
        elif mode == "login_admin":
            ctk.CTkButton(
                frame_header,
                text="Login Pasien",
                width=112,
                height=34,
                command=self.tampilkan_login,
                fg_color="#f0fdfa",
                hover_color="#ccfbf1",
                text_color="#0f766e",
                border_width=1,
                border_color="#99f6e4",
                corner_radius=10,
                font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold")
            ).pack(side="right")
        elif mode == "logged_in":
            ctk.CTkButton(
                frame_header,
                text="Logout",
                width=82,
                height=34,
                command=self.logout,
                fg_color="#fff1f2",
                hover_color="#ffe4e6",
                text_color="#f43f5e",
                border_width=1,
                border_color="#fecdd3",
                corner_radius=10,
                font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold")
            ).pack(side="right")

        ctk.CTkFrame(header_bar, height=1, fg_color="#e2e8f0", corner_radius=0).pack(fill="x", side="bottom")

    def _buat_stat_card(self, parent, judul, value_color="#0f172a", bg_color="#ffffff", border_color="#e2e8f0"):
        box = ctk.CTkFrame(
            parent,
            corner_radius=12,
            fg_color=bg_color,
            border_width=1,
            border_color=border_color
        )
        ctk.CTkLabel(
            box,
            text=judul,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=10, weight="bold"),
            text_color="#64748b"
        ).pack(anchor="w", padx=12, pady=(8, 0))
        lbl_val = ctk.CTkLabel(
            box,
            text="0",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=18, weight="bold"),
            text_color=value_color
        )
        lbl_val.pack(anchor="w", padx=12, pady=(0, 8))
        return box, lbl_val

    def logout(self):
        self.user_aktif = None
        self.admin_aktif = None
        self.nota_aktif = None
        self.tampilkan_login()

# =========================================================================
# HALAMAN 1: LOGIN PASIEN (CENTERED CARD 760px)
# =========================================================================

    def tampilkan_login(self, pesan_sukses=""):
        self._clear_container()
        self._buat_header(mode="login")

        card = self._buat_area_tengah(lebar_kartu=760)

        banner = ctk.CTkFrame(
            card,
            corner_radius=12,
            fg_color="#f0fdfa",
            border_width=1,
            border_color="#ccfbf1"
        )
        banner.pack(padx=20, pady=(20, 14), fill="x")

        ctk.CTkLabel(
            banner,
            text="LOGIN PASIEN",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=10, weight="bold"),
            text_color="#0d9488"
        ).pack(anchor="w", padx=14, pady=(8, 1))

        ctk.CTkLabel(
            banner,
            text="Masuk untuk Cek No. Nota & Pembayaran",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=14, weight="bold"),
            text_color="#0f172a"
        ).pack(anchor="w", padx=14, pady=(0, 8))

        body_cols = ctk.CTkFrame(card, fg_color="transparent")
        body_cols.pack(padx=20, pady=(0, 20), fill="x")
        body_cols.columnconfigure(0, weight=3, uniform="login_cols")
        body_cols.columnconfigure(1, weight=2, uniform="login_cols")

        left_col = ctk.CTkFrame(body_cols, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        right_col = ctk.CTkFrame(body_cols, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        self.entry_user = self._buat_input(
            left_col,
            "Nama Pasien:",
            "Contoh: Nancy / Alwan / Samudra / Izul",
            height=38
        )
        self.entry_user.bind("<Return>", lambda e: self.entry_pass.focus())

        self.entry_pass = self._buat_input(
            left_col,
            "Password:",
            "Masukkan password",
            height=38
        )
        self.entry_pass.configure(show="•")
        self.entry_pass.bind("<Return>", lambda e: self.proses_login())

        btn_row = ctk.CTkFrame(left_col, fg_color="transparent")
        btn_row.pack(pady=(12, 4), fill="x")

        ctk.CTkButton(
            btn_row,
            text="LOGIN",
            command=self.proses_login,
            fg_color="#0d9488",
            hover_color="#0f766e",
            text_color="#ffffff",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=13, weight="bold"),
            height=40
        ).pack(side="left", expand=True, fill="x", padx=(0, 5))

        ctk.CTkButton(
            btn_row,
            text="Daftar Pasien Baru",
            command=self.tampilkan_daftar,
            fg_color="#f0fdfa",
            hover_color="#ccfbf1",
            text_color="#0f766e",
            border_width=1,
            border_color="#99f6e4",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=40
        ).pack(side="right", expand=True, fill="x", padx=(5, 0))

        self.lbl_login_status = ctk.CTkLabel(
            left_col,
            text=pesan_sukses,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold"),
            text_color="#0d9488" if pesan_sukses else "#f43f5e",
            wraplength=390,
            justify="left"
        )
        self.lbl_login_status.pack(anchor="w", pady=(6, 0))

        info_box = ctk.CTkFrame(
            right_col,
            corner_radius=12,
            fg_color="#f8fafc",
            border_width=1,
            border_color="#e2e8f0"
        )
        info_box.pack(pady=(2, 0), fill="both", expand=True)

        ctk.CTkLabel(
            info_box,
            text="AKUN DEMO TERDAFTAR (SQLite)",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=10, weight="bold"),
            text_color="#64748b"
        ).pack(anchor="w", padx=14, pady=(12, 8))

        ctk.CTkLabel(
            info_box,
            text="• Nancy     : Pasien BPJS (pass: 123)\n"
                 "• Alwan     : Pasien Asuransi (pass: 123)\n"
                 "• Samudra : Pasien Umum (pass: 123)\n"
                 "• Izul          : Pasien BPJS (pass: 123)",
            justify="left",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11),
            text_color="#334155"
        ).pack(anchor="w", padx=14)

        ctk.CTkFrame(info_box, height=1, fg_color="#e2e8f0").pack(fill="x", padx=14, pady=12)

        ctk.CTkLabel(
            info_box,
            text="Admin Kasir: tombol Pojok Kanan\n"
                 "Username: admin  |  Pass: admin123",
            justify="left",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11),
            text_color="#475569"
        ).pack(anchor="w", padx=14, pady=(0, 14))

        self.entry_user.focus()

    def proses_login(self):
        nama = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()

        if not nama or not password:
            self.lbl_login_status.configure(text="Nama pasien dan password wajib diisi!", text_color="#f43f5e")
            return

        akun = self.db.login_pasien(nama, password)
        if akun:
            self.user_aktif = akun
            self.admin_aktif = None
            self.nota_aktif = None
            self.tampilkan_pasien()
        else:
            self.lbl_login_status.configure(
                text="Login gagal! Nama pasien belum terdaftar atau password salah.",
                text_color="#f43f5e"
            )

# =========================================================================
# HALAMAN 2: LOGIN ADMIN / KASIR (CENTERED CARD 760px)
# =========================================================================

    def tampilkan_login_admin(self):
        self._clear_container()
        self._buat_header(mode="login_admin")

        card = self._buat_area_tengah(lebar_kartu=760)

        banner = ctk.CTkFrame(
            card,
            corner_radius=12,
            fg_color="#f0fdfa",
            border_width=1,
            border_color="#ccfbf1"
        )
        banner.pack(padx=20, pady=(20, 14), fill="x")

        ctk.CTkLabel(
            banner,
            text="LOGIN ADMIN / KASIR",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=10, weight="bold"),
            text_color="#0d9488"
        ).pack(anchor="w", padx=14, pady=(8, 1))

        ctk.CTkLabel(
            banner,
            text="Kelola Tagihan Pasien & Database Klinik",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=14, weight="bold"),
            text_color="#0f172a"
        ).pack(anchor="w", padx=14, pady=(0, 8))

        body_cols = ctk.CTkFrame(card, fg_color="transparent")
        body_cols.pack(padx=20, pady=(0, 20), fill="x")
        body_cols.columnconfigure(0, weight=3, uniform="admin_login_cols")
        body_cols.columnconfigure(1, weight=2, uniform="admin_login_cols")

        left_col = ctk.CTkFrame(body_cols, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        right_col = ctk.CTkFrame(body_cols, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        self.entry_admin_user = self._buat_input(
            left_col,
            "Username Admin:",
            "Masukkan username (admin)",
            height=38
        )
        self.entry_admin_user.bind("<Return>", lambda e: self.entry_admin_pass.focus())

        self.entry_admin_pass = self._buat_input(
            left_col,
            "Password Admin:",
            "Masukkan password",
            height=38
        )
        self.entry_admin_pass.configure(show="•")
        self.entry_admin_pass.bind("<Return>", lambda e: self.proses_login_admin())

        btn_row = ctk.CTkFrame(left_col, fg_color="transparent")
        btn_row.pack(pady=(12, 4), fill="x")

        ctk.CTkButton(
            btn_row,
            text="LOGIN ADMIN",
            command=self.proses_login_admin,
            fg_color="#0d9488",
            hover_color="#0f766e",
            text_color="#ffffff",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=13, weight="bold"),
            height=40
        ).pack(side="left", expand=True, fill="x", padx=(0, 5))

        ctk.CTkButton(
            btn_row,
            text="Kembali",
            command=self.tampilkan_login,
            fg_color="#ffffff",
            hover_color="#fff1f2",
            text_color="#f43f5e",
            border_width=1,
            border_color="#fecdd3",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=40
        ).pack(side="right", expand=True, fill="x", padx=(5, 0))

        self.lbl_admin_login_status = ctk.CTkLabel(
            left_col,
            text="",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold"),
            text_color="#f43f5e",
            wraplength=390,
            justify="left"
        )
        self.lbl_admin_login_status.pack(anchor="w", pady=(6, 0))

        info_box = ctk.CTkFrame(
            right_col,
            corner_radius=12,
            fg_color="#f8fafc",
            border_width=1,
            border_color="#e2e8f0"
        )
        info_box.pack(pady=(2, 0), fill="both", expand=True)

        ctk.CTkLabel(
            info_box,
            text="AKUN & HAK AKSES ADMIN",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=10, weight="bold"),
            text_color="#64748b"
        ).pack(anchor="w", padx=14, pady=(12, 8))

        ctk.CTkLabel(
            info_box,
            text="• Username : admin\n"
                 "• Password : admin123",
            justify="left",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold"),
            text_color="#0f766e"
        ).pack(anchor="w", padx=14)

        ctk.CTkFrame(info_box, height=1, fg_color="#e2e8f0").pack(fill="x", padx=14, pady=10)

        ctk.CTkLabel(
            info_box,
            text="1. Menentukan biaya tindakan & obat.\n"
                 "2. Menerbitkan No. Nota (NOTA-xxx).\n"
                 "3. Memantau database pasien &\n"
                 "    status pembayaran di dashboard.",
            justify="left",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11),
            text_color="#334155"
        ).pack(anchor="w", padx=14, pady=(0, 14))

        self.entry_admin_user.focus()

    def proses_login_admin(self):
        username = self.entry_admin_user.get().strip()
        password = self.entry_admin_pass.get().strip()

        if not username or not password:
            self.lbl_admin_login_status.configure(text="Username dan password admin wajib diisi!")
            return

        admin = self.db.login_admin(username, password)
        if admin:
            self.admin_aktif = admin
            self.user_aktif = None
            self.tampilkan_admin()
        else:
            self.lbl_admin_login_status.configure(text="Login admin gagal! Username atau password salah.")

# =========================================================================
# HALAMAN 3: DAFTAR PASIEN BARU (CENTERED CARD 540px)
# =========================================================================

    def tampilkan_daftar(self):
        self._clear_container()
        self._buat_header(mode="daftar")

        card = self._buat_area_tengah(lebar_kartu=540)

        banner = ctk.CTkFrame(
            card,
            corner_radius=12,
            fg_color="#f0fdfa",
            border_width=1,
            border_color="#ccfbf1"
        )
        banner.pack(padx=20, pady=(20, 14), fill="x")

        ctk.CTkLabel(
            banner,
            text="PENDAFTARAN PASIEN",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=10, weight="bold"),
            text_color="#0d9488"
        ).pack(anchor="w", padx=14, pady=(8, 1))

        ctk.CTkLabel(
            banner,
            text="Registrasi Pasien Umum Baru",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=14, weight="bold"),
            text_color="#0f172a"
        ).pack(anchor="w", padx=14, pady=(0, 8))

        form_wrap = ctk.CTkFrame(card, fg_color="transparent")
        form_wrap.pack(padx=24, pady=(0, 20), fill="x")

        self.entry_reg_nama = self._buat_input(
            form_wrap,
            "Nama Pasien Baru:",
            "Masukkan nama lengkap pasien",
            height=38
        )
        self.entry_reg_nama.bind("<Return>", lambda e: self.entry_reg_pass.focus())

        self.entry_reg_pass = self._buat_input(
            form_wrap,
            "Password (Default: 123):",
            "Kosongkan untuk password default 123",
            height=38
        )
        self.entry_reg_pass.insert(0, "123")
        self.entry_reg_pass.bind("<Return>", lambda e: self.proses_daftar())

        btn_row = ctk.CTkFrame(form_wrap, fg_color="transparent")
        btn_row.pack(pady=(12, 4), fill="x")

        ctk.CTkButton(
            btn_row,
            text="Daftar Sebagai Pasien Umum",
            command=self.proses_daftar,
            fg_color="#0d9488",
            hover_color="#0f766e",
            text_color="#ffffff",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=40
        ).pack(side="left", expand=True, fill="x", padx=(0, 5))

        ctk.CTkButton(
            btn_row,
            text="Kembali ke Login",
            command=self.tampilkan_login,
            fg_color="#ffffff",
            hover_color="#fff1f2",
            text_color="#f43f5e",
            border_width=1,
            border_color="#fecdd3",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=40
        ).pack(side="right", expand=True, fill="x", padx=(5, 0))

        self.lbl_reg_status = ctk.CTkLabel(
            form_wrap,
            text="",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold"),
            text_color="#f43f5e",
            wraplength=460
        )
        self.lbl_reg_status.pack(pady=(6, 0))

        self.entry_reg_nama.focus()

    def proses_daftar(self):
        nama = self.entry_reg_nama.get().strip()
        password = self.entry_reg_pass.get().strip() or "123"

        sukses, pesan = self.db.daftar_pasien_baru(nama, password)
        if sukses:
            self.tampilkan_login(pesan_sukses=pesan)
        else:
            self.lbl_reg_status.configure(text=pesan, text_color="#f43f5e")

# =========================================================================
# HALAMAN 4: DASHBOARD ADMIN (STAT CARDS + FULL-WIDTH TABEL SQLite)
# =========================================================================

    def tampilkan_admin(self, tab_awal="Buat Tagihan"):
        self._clear_container()
        self._buat_header(mode="logged_in")

        workspace = ctk.CTkFrame(self.container, fg_color="transparent")
        workspace.pack(padx=24, pady=(14, 18), fill="both", expand=True)

        # Baris atas: Judul & 3 Kartu Statistik Mini
        top_row = ctk.CTkFrame(workspace, fg_color="transparent")
        top_row.pack(fill="x", pady=(0, 10))
        top_row.columnconfigure(0, weight=3)
        top_row.columnconfigure(1, weight=1, uniform="stat_cols")
        top_row.columnconfigure(2, weight=1, uniform="stat_cols")
        top_row.columnconfigure(3, weight=1, uniform="stat_cols")

        title_box = ctk.CTkFrame(
            top_row,
            corner_radius=12,
            fg_color="#f0fdfa",
            border_width=1,
            border_color="#ccfbf1"
        )
        title_box.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        ctk.CTkLabel(
            title_box,
            text=f"DASHBOARD ADMIN • {self.admin_aktif['nama_admin'].upper()}",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=10, weight="bold"),
            text_color="#0d9488"
        ).pack(anchor="w", padx=14, pady=(8, 0))

        ctk.CTkLabel(
            title_box,
            text="Input Tagihan & Pantau Database SQLite",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=14, weight="bold"),
            text_color="#0f172a"
        ).pack(anchor="w", padx=14, pady=(0, 8))

        card_p, self.lbl_stat_pasien = self._buat_stat_card(
            top_row, "TOTAL PASIEN", value_color="#0f172a", bg_color="#ffffff", border_color="#e2e8f0"
        )
        card_p.grid(row=0, column=1, sticky="nsew", padx=4)

        card_b, self.lbl_stat_belum = self._buat_stat_card(
            top_row, "BELUM BAYAR", value_color="#c2410c", bg_color="#fff7ed", border_color="#fed7aa"
        )
        card_b.grid(row=0, column=2, sticky="nsew", padx=4)

        card_l, self.lbl_stat_lunas = self._buat_stat_card(
            top_row, "LUNAS", value_color="#0f766e", bg_color="#f0fdfa", border_color="#99f6e4"
        )
        card_l.grid(row=0, column=3, sticky="nsew", padx=(4, 0))

        # Area utama: Tabview memenuhi seluruh ruang tersisa saat maximize
        tab_card = ctk.CTkFrame(
            workspace,
            corner_radius=16,
            fg_color="#ffffff",
            border_width=1,
            border_color="#e2e8f0"
        )
        tab_card.pack(fill="both", expand=True)

        self.tabview = ctk.CTkTabview(
            tab_card,
            fg_color="#ffffff",
            corner_radius=12,
            segmented_button_fg_color="#e2e8f0",
            segmented_button_selected_color="#0d9488",
            segmented_button_selected_hover_color="#0f766e",
            segmented_button_unselected_color="#64748b",
            segmented_button_unselected_hover_color="#475569",
            text_color="#ffffff"
        )
        self.tabview.pack(padx=14, pady=(6, 12), fill="both", expand=True)

        tab_kasir = self.tabview.add("Buat Tagihan")
        tab_trx = self.tabview.add("Database Transaksi")
        tab_pasien = self.tabview.add("Database Pasien")

        self._bangun_tab_buat_tagihan(tab_kasir)
        self._bangun_tab_transaksi(tab_trx)
        self._bangun_tab_pasien(tab_pasien)

        self._muat_tabel_transaksi()
        self._muat_tabel_pasien()
        self._update_admin_stats()

        self.tabview.set(tab_awal)

    def _update_admin_stats(self):
        semua_pasien = self.db.ambil_semua_pasien()
        semua_trx = self.db.ambil_semua_transaksi()
        belum = sum(1 for t in semua_trx if t["status"] == "BELUM BAYAR")
        lunas = sum(1 for t in semua_trx if t["status"] == "LUNAS")
        self.lbl_stat_pasien.configure(text=str(len(semua_pasien)))
        self.lbl_stat_belum.configure(text=str(belum))
        self.lbl_stat_lunas.configure(text=str(lunas))

    def _bangun_tab_buat_tagihan(self, parent):
        # Wrapper pemusat agar form tetap proporsional (720px) meski layar di-maximize
        center_tab = ctk.CTkFrame(parent, fg_color="transparent")
        center_tab.pack(fill="both", expand=True)
        center_tab.grid_columnconfigure(0, weight=1, minsize=12)
        center_tab.grid_columnconfigure(1, weight=0, minsize=720)
        center_tab.grid_columnconfigure(2, weight=1, minsize=12)
        center_tab.grid_rowconfigure(0, weight=1)
        center_tab.grid_rowconfigure(1, weight=0)
        center_tab.grid_rowconfigure(2, weight=1)

        cols = ctk.CTkFrame(center_tab, fg_color="transparent")
        cols.grid(row=1, column=1, sticky="ew", pady=12)
        cols.columnconfigure(0, weight=1, uniform="admin_cols")
        cols.columnconfigure(1, weight=1, uniform="admin_cols")

        left_col = ctk.CTkFrame(cols, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        right_col = ctk.CTkFrame(cols, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(14, 0))

        # --- Kolom Kiri: Pilih Pasien ---
        ctk.CTkLabel(
            left_col,
            text="Pilih Pasien Terdaftar:",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#1e293b"
        ).pack(anchor="w", pady=(3, 2))

        daftar_pasien = self.db.ambil_semua_pasien()
        self._map_pasien_admin = {p["id_pasien"]: p for p in daftar_pasien}
        opsi_dropdown = [
            f"{p['id_pasien']} | {p['nama_pasien']} ({p['jenis_pasien']})"
            for p in daftar_pasien
        ] or ["Belum ada pasien"]

        self.combo_pasien_admin = ctk.CTkOptionMenu(
            left_col,
            values=opsi_dropdown,
            command=self._pilih_pasien_admin,
            fg_color="#f0fdfa",
            button_color="#0d9488",
            button_hover_color="#0f766e",
            text_color="#0f766e",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=34
        )
        self.combo_pasien_admin.pack(pady=(0, 6), fill="x")

        # Baris sejajar: ID Pasien & Jenis Kepesertaan
        row_info = ctk.CTkFrame(left_col, fg_color="transparent")
        row_info.pack(fill="x")
        row_info.columnconfigure(0, weight=1)
        row_info.columnconfigure(1, weight=2)

        col_id = ctk.CTkFrame(row_info, fg_color="transparent")
        col_id.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        col_jenis = ctk.CTkFrame(row_info, fg_color="transparent")
        col_jenis.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        self.entry_admin_id = self._buat_input(col_id, "ID Pasien:", "", locked=True, height=34)
        self.entry_admin_id.configure(width=90)

        self.entry_admin_jenis = self._buat_input(col_jenis, "Jenis Kepesertaan:", "", locked=True, height=34)
        self.entry_admin_kartu = self._buat_input(left_col, "No. BPJS / No. Polis:", "", locked=True, height=34)

        if daftar_pasien:
            self._pilih_pasien_admin(opsi_dropdown[0])

        # --- Kolom Kanan: Input Harga oleh Admin ---
        self.entry_admin_tindakan = self._buat_input(right_col, "Biaya Tindakan Medis (Rp):", "0", height=34)
        self.entry_admin_obat = self._buat_input(right_col, "Biaya Obat-obatan (Rp):", "0", height=34)

        btn_row = ctk.CTkFrame(right_col, fg_color="transparent")
        btn_row.pack(pady=(10, 8), fill="x")

        ctk.CTkButton(
            btn_row,
            text="Buat Tagihan & No. Nota",
            command=self._buat_tagihan_admin,
            fg_color="#0d9488",
            hover_color="#0f766e",
            text_color="#ffffff",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=38
        ).pack(side="left", expand=True, fill="x", padx=(0, 5))

        ctk.CTkButton(
            btn_row,
            text="Reset",
            command=self._reset_form_admin,
            fg_color="#ffffff",
            hover_color="#fff1f2",
            text_color="#f43f5e",
            border_width=1,
            border_color="#fecdd3",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=38,
            width=82
        ).pack(side="right", padx=(5, 0))

        self.box_admin_hasil = ctk.CTkFrame(
            right_col,
            corner_radius=12,
            fg_color="#f8fafc",
            border_width=1,
            border_color="#e2e8f0"
        )
        self.box_admin_hasil.pack(pady=(2, 0), fill="both", expand=True)

        self.lbl_admin_hasil = ctk.CTkLabel(
            self.box_admin_hasil,
            text="Tagihan yang dibuat akan berstatus BELUM BAYAR.\nBerikan No. Nota kepada pasien untuk pembayaran.",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold"),
            text_color="#64748b",
            wraplength=310,
            justify="center"
        )
        self.lbl_admin_hasil.pack(expand=True, padx=12, pady=12)

    def _pilih_pasien_admin(self, pilihan):
        if " | " not in pilihan:
            return
        id_p = pilihan.split(" | ", 1)[0].strip()
        pasien = self._map_pasien_admin.get(id_p)
        if not pasien:
            return
        self.selected_id_pasien_admin = id_p
        self._set_entry_readonly(self.entry_admin_id, pasien["id_pasien"])
        self._set_entry_readonly(self.entry_admin_jenis, pasien["jenis_pasien"])
        self._set_entry_readonly(self.entry_admin_kartu, pasien.get("no_kartu") or "-")

    def _reset_form_admin(self):
        self.entry_admin_tindakan.delete(0, "end")
        self.entry_admin_obat.delete(0, "end")
        self.box_admin_hasil.configure(fg_color="#f8fafc", border_color="#e2e8f0")
        self.lbl_admin_hasil.configure(
            text="Tagihan yang dibuat akan berstatus BELUM BAYAR.\nBerikan No. Nota kepada pasien untuk pembayaran.",
            text_color="#64748b"
        )
        self.entry_admin_tindakan.focus()

    def _buat_tagihan_admin(self):
        try:
            if not self.selected_id_pasien_admin:
                self.lbl_admin_hasil.configure(text="Pilih pasien terlebih dahulu!", text_color="#f43f5e")
                return

            pasien = self._map_pasien_admin[self.selected_id_pasien_admin]
            raw_tindakan = self.entry_admin_tindakan.get().strip().replace(",", "") or "0"
            raw_obat = self.entry_admin_obat.get().strip().replace(",", "") or "0"

            tindakan = float(raw_tindakan)
            obat = float(raw_obat)

            if tindakan < 0 or obat < 0:
                self.box_admin_hasil.configure(fg_color="#fff1f2", border_color="#fecdd3")
                self.lbl_admin_hasil.configure(text="Nominal biaya tidak boleh negatif!", text_color="#f43f5e")
                return

            if tindakan == 0 and obat == 0:
                self.box_admin_hasil.configure(fg_color="#fff1f2", border_color="#fecdd3")
                self.lbl_admin_hasil.configure(
                    text="Masukkan minimal satu nominal biaya tindakan atau obat!",
                    text_color="#f43f5e"
                )
                return

            id_p = pasien["id_pasien"]
            nama = pasien["nama_pasien"]
            jenis = pasien["jenis_pasien"]
            no_kartu = pasien.get("no_kartu")

            # Penerapan OOP 4 Pilar di sisi Admin saat menghitung tagihan
            if jenis == "Pasien Umum":
                obj_pasien = PasienUmum(id_p, nama, tindakan, obat)
            elif jenis == "Pasien BPJS":
                obj_pasien = PasienBPJS(id_p, nama, tindakan, obat, no_kartu or "-")
            else:
                obj_pasien = PasienAsuransi(id_p, nama, tindakan, obat, no_kartu or "-", 20.0)

            total = obj_pasien.hitung_tagihan()

            no_nota = self.db.simpan_transaksi(
                id_pasien=id_p,
                biaya_tindakan=tindakan,
                biaya_obat=obat,
                total_bayar=total,
                jenis_pasien_nota=jenis,
                no_kartu_nota=no_kartu,
                status="BELUM BAYAR"
            )

            if no_nota is not None:
                kode_nota = DatabaseKlinik.format_no_nota(no_nota)
                self.entry_admin_tindakan.delete(0, "end")
                self.entry_admin_obat.delete(0, "end")
                self.box_admin_hasil.configure(fg_color="#f0fdfa", border_color="#99f6e4")
                self.lbl_admin_hasil.configure(
                    text=f"Tagihan Berhasil Dibuat!\n"
                         f"No. Nota: {kode_nota}  •  {nama}\n"
                         f"Total Tagihan: Rp {total:,.0f} (BELUM BAYAR)",
                    text_color="#0f766e"
                )
                self._muat_tabel_transaksi()
                self._muat_tabel_pasien()
                self._update_admin_stats()
            else:
                self.box_admin_hasil.configure(fg_color="#fff1f2", border_color="#fecdd3")
                self.lbl_admin_hasil.configure(text="Gagal menyimpan tagihan ke SQLite!", text_color="#f43f5e")

        except ValueError:
            self.box_admin_hasil.configure(fg_color="#fff1f2", border_color="#fecdd3")
            self.lbl_admin_hasil.configure(text="Error: Format input angka tidak valid!", text_color="#f43f5e")

    def _bangun_tab_transaksi(self, parent):
        wrap_table = ctk.CTkFrame(parent, fg_color="#ffffff", corner_radius=10, border_width=1, border_color="#e2e8f0")
        wrap_table.pack(padx=6, pady=(4, 8), fill="both", expand=True)

        kolom = ("no_nota", "pasien", "kategori", "tindakan", "obat", "total", "status")
        self.tree_transaksi = ttk.Treeview(
            wrap_table,
            columns=kolom,
            show="headings",
            style="Klinik.Treeview"
        )
        headers = [
            ("no_nota", "No. Nota", 84, 76, False, "center"),
            ("pasien", "Pasien", 155, 125, True, "w"),
            ("kategori", "Kategori", 118, 102, True, "center"),
            ("tindakan", "Tindakan", 92, 82, False, "e"),
            ("obat", "Obat", 88, 78, False, "e"),
            ("total", "Total Bayar", 98, 86, False, "e"),
            ("status", "Status", 100, 88, False, "center"),
        ]
        for col, text, width, minwidth, stretch, anchor in headers:
            self.tree_transaksi.heading(col, text=text)
            self.tree_transaksi.column(col, width=width, minwidth=minwidth, stretch=stretch, anchor=anchor)

        self.tree_transaksi.tag_configure("belum", background="#fff7ed", foreground="#c2410c")
        self.tree_transaksi.tag_configure("lunas", background="#f0fdfa", foreground="#0f766e")

        scroll_y = ttk.Scrollbar(wrap_table, orient="vertical", command=self.tree_transaksi.yview)
        self.tree_transaksi.configure(yscrollcommand=scroll_y.set)

        self.tree_transaksi.pack(side="left", fill="both", expand=True, padx=(2, 0), pady=2)
        scroll_y.pack(side="right", fill="y", padx=(0, 2), pady=2)

        action_bar = ctk.CTkFrame(parent, fg_color="transparent")
        action_bar.pack(padx=6, pady=(0, 2), fill="x")

        ctk.CTkButton(
            action_bar,
            text="Refresh",
            width=82,
            height=32,
            command=self._refresh_semua_admin,
            fg_color="#f0fdfa",
            hover_color="#ccfbf1",
            text_color="#0f766e",
            border_width=1,
            border_color="#99f6e4",
            corner_radius=8,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold")
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            action_bar,
            text="Cetak Nota Terpilih",
            width=136,
            height=32,
            command=self._cetak_nota_admin,
            fg_color="#0d9488",
            hover_color="#0f766e",
            text_color="#ffffff",
            corner_radius=8,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold")
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            action_bar,
            text="Hapus Terpilih",
            width=112,
            height=32,
            command=self._hapus_transaksi_admin,
            fg_color="#ffffff",
            hover_color="#fff1f2",
            text_color="#f43f5e",
            border_width=1,
            border_color="#fecdd3",
            corner_radius=8,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold")
        ).pack(side="left")

        self.lbl_trx_status = ctk.CTkLabel(
            action_bar,
            text="",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold"),
            text_color="#0d9488"
        )
        self.lbl_trx_status.pack(side="right", padx=6)

    def _refresh_semua_admin(self):
        self._muat_tabel_transaksi()
        self._muat_tabel_pasien()
        self._update_admin_stats()
        self.lbl_trx_status.configure(text="Data diperbarui!", text_color="#0d9488")

    def _muat_tabel_transaksi(self):
        for item in self.tree_transaksi.get_children():
            self.tree_transaksi.delete(item)
        for row in self.db.ambil_semua_transaksi():
            kode = DatabaseKlinik.format_no_nota(row["no_nota"])
            pasien_str = f"{row['id_pasien']} • {row['nama_pasien']}"
            tag = "lunas" if row["status"] == "LUNAS" else "belum"
            self.tree_transaksi.insert(
                "",
                "end",
                values=(
                    kode,
                    pasien_str,
                    row["jenis_pasien"],
                    f"Rp {row['biaya_tindakan']:,.0f}",
                    f"Rp {row['biaya_obat']:,.0f}",
                    f"Rp {row['total_bayar']:,.0f}",
                    row["status"],
                ),
                tags=(tag,)
            )

    def _cetak_nota_admin(self):
        pilihan = self.tree_transaksi.selection()
        if not pilihan:
            self.lbl_trx_status.configure(text="Pilih baris transaksi dulu!", text_color="#f43f5e")
            return
        kode = self.tree_transaksi.item(pilihan[0])["values"][0]
        no_nota = DatabaseKlinik.parse_no_nota(kode)
        nota = self.db.ambil_transaksi_by_nota(no_nota)
        if nota:
            obj_pasien = self._buat_objek_pasien_dari_nota(nota)
            buat_nota_html(obj_pasien, no_nota=nota["no_nota"], status=nota["status"])
            self.lbl_trx_status.configure(text=f"Membuka {kode}", text_color="#0d9488")

    def _hapus_transaksi_admin(self):
        pilihan = self.tree_transaksi.selection()
        if not pilihan:
            self.lbl_trx_status.configure(text="Pilih baris transaksi dulu!", text_color="#f43f5e")
            return
        kode = self.tree_transaksi.item(pilihan[0])["values"][0]
        no_nota = DatabaseKlinik.parse_no_nota(kode)
        if messagebox.askyesno("Konfirmasi Hapus", f"Hapus transaksi {kode} dari database?"):
            if self.db.hapus_transaksi(no_nota):
                self._muat_tabel_transaksi()
                self._muat_tabel_pasien()
                self._update_admin_stats()
                self.lbl_trx_status.configure(text=f"{kode} dihapus.", text_color="#0d9488")

    def _bangun_tab_pasien(self, parent):
        wrap_table = ctk.CTkFrame(parent, fg_color="#ffffff", corner_radius=10, border_width=1, border_color="#e2e8f0")
        wrap_table.pack(padx=6, pady=(4, 8), fill="both", expand=True)

        kolom = ("id_pasien", "nama_pasien", "jenis_pasien", "no_kartu", "total_trx", "belum_bayar")
        self.tree_pasien = ttk.Treeview(
            wrap_table,
            columns=kolom,
            show="headings",
            style="Klinik.Treeview"
        )
        headers = [
            ("id_pasien", "ID Pasien", 88, 76, False, "center"),
            ("nama_pasien", "Nama Pasien", 190, 140, True, "w"),
            ("jenis_pasien", "Kategori", 140, 115, True, "center"),
            ("no_kartu", "No. BPJS / Polis", 135, 110, True, "center"),
            ("total_trx", "Total Nota", 90, 80, False, "center"),
            ("belum_bayar", "Belum Bayar", 95, 85, False, "center"),
        ]
        for col, text, width, minwidth, stretch, anchor in headers:
            self.tree_pasien.heading(col, text=text)
            self.tree_pasien.column(col, width=width, minwidth=minwidth, stretch=stretch, anchor=anchor)

        scroll_y = ttk.Scrollbar(wrap_table, orient="vertical", command=self.tree_pasien.yview)
        self.tree_pasien.configure(yscrollcommand=scroll_y.set)

        self.tree_pasien.pack(side="left", fill="both", expand=True, padx=(2, 0), pady=2)
        scroll_y.pack(side="right", fill="y", padx=(0, 2), pady=2)

        action_bar = ctk.CTkFrame(parent, fg_color="transparent")
        action_bar.pack(padx=6, pady=(0, 2), fill="x")

        ctk.CTkButton(
            action_bar,
            text="Refresh Data Pasien",
            width=142,
            height=32,
            command=self._refresh_semua_admin,
            fg_color="#f0fdfa",
            hover_color="#ccfbf1",
            text_color="#0f766e",
            border_width=1,
            border_color="#99f6e4",
            corner_radius=8,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold")
        ).pack(side="left")

        ctk.CTkLabel(
            action_bar,
            text="Akun pasien baru terdaftar otomatis dari menu Daftar Pasien.",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11),
            text_color="#64748b"
        ).pack(side="right", padx=6)

    def _muat_tabel_pasien(self):
        for item in self.tree_pasien.get_children():
            self.tree_pasien.delete(item)
        for p in self.db.ambil_semua_pasien():
            self.tree_pasien.insert(
                "",
                "end",
                values=(
                    p["id_pasien"],
                    p["nama_pasien"],
                    p["jenis_pasien"],
                    p.get("no_kartu") or "-",
                    p["total_transaksi"],
                    p["belum_bayar"],
                )
            )

# =========================================================================
# HALAMAN 5: PORTAL PASIEN (CENTERED CARD 800px — TANPA MENU QRIS/DLL)
# =========================================================================

    def tampilkan_pasien(self, pesan="", pesan_error=False, nota_aktif=None):
        self._clear_container()
        self._buat_header(mode="logged_in")

        self.nota_aktif = nota_aktif

        card = self._buat_area_tengah(lebar_kartu=800)

        jenis_aktif = self.user_aktif["jenis_pasien"]

        banner = ctk.CTkFrame(
            card,
            corner_radius=12,
            fg_color="#f0fdfa",
            border_width=1,
            border_color="#ccfbf1"
        )
        banner.pack(padx=20, pady=(20, 12), fill="x")

        ctk.CTkLabel(
            banner,
            text=f"PORTAL PASIEN • {jenis_aktif.upper()}",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=10, weight="bold"),
            text_color="#0d9488"
        ).pack(anchor="w", padx=14, pady=(7, 1))

        ctk.CTkLabel(
            banner,
            text="Profil Kepesertaan & Pembayaran No. Nota",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=14, weight="bold"),
            text_color="#0f172a"
        ).pack(anchor="w", padx=14, pady=(0, 7))

        body_cols = ctk.CTkFrame(card, fg_color="transparent")
        body_cols.pack(padx=20, pady=(0, 18), fill="x")
        body_cols.columnconfigure(0, weight=5, uniform="portal_cols")
        body_cols.columnconfigure(1, weight=6, uniform="portal_cols")

        left_col = ctk.CTkFrame(body_cols, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="new", padx=(0, 14))

        right_col = ctk.CTkFrame(body_cols, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        # --- Kolom Kiri: Profil & Upgrade Kepesertaan ---
        self.entry_id = self._buat_input(left_col, "ID Pasien:", "", locked=True, height=34)
        self.entry_nama = self._buat_input(left_col, "Nama Pasien:", "", locked=True, height=34)

        ctk.CTkLabel(
            left_col,
            text="Jenis Kepesertaan Pasien:",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#1e293b"
        ).pack(anchor="w", pady=(3, 2))

        self.combo_jenis = ctk.CTkOptionMenu(
            left_col,
            values=["Pasien Umum", "Pasien BPJS", "Pasien Asuransi"],
            fg_color="#f0fdfa",
            button_color="#0d9488",
            text_color="#0f766e",
            text_color_disabled="#0f766e",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            height=34,
            state="disabled"
        )
        self.combo_jenis.pack(pady=(0, 6), fill="x")

        self.frame_extra = ctk.CTkFrame(left_col, fg_color="transparent")
        self._isi_profil_pasien()

        # --- Kolom Kanan: Input No. Nota & Daftar Tagihan Saya ---
        ctk.CTkLabel(
            right_col,
            text="Masukkan No. Nota dari Admin:",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#1e293b"
        ).pack(anchor="w", pady=(3, 2))

        nota_row = ctk.CTkFrame(right_col, fg_color="transparent")
        nota_row.pack(fill="x", pady=(0, 6))

        self.entry_no_nota = ctk.CTkEntry(
            nota_row,
            placeholder_text="Contoh: NOTA-001 atau 1",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12),
            fg_color="#f8fafc",
            border_color="#cbd5e1",
            text_color="#1e293b",
            placeholder_text_color="#94a3b8",
            corner_radius=10,
            height=34
        )
        self.entry_no_nota.pack(side="left", expand=True, fill="x", padx=(0, 6))
        self.entry_no_nota.bind("<Return>", lambda e: self._cek_nota_dari_input())

        ctk.CTkButton(
            nota_row,
            text="Cek Nota",
            width=86,
            height=34,
            command=self._cek_nota_dari_input,
            fg_color="#0d9488",
            hover_color="#0f766e",
            text_color="#ffffff",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold")
        ).pack(side="right")

        ctk.CTkLabel(
            right_col,
            text="Tagihan Saya (klik untuk memuat otomatis):",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold"),
            text_color="#64748b"
        ).pack(anchor="w", pady=(2, 2))

        self.scroll_tagihan = ctk.CTkScrollableFrame(
            right_col,
            height=84,
            fg_color="#f8fafc",
            border_width=1,
            border_color="#e2e8f0",
            corner_radius=10
        )
        self.scroll_tagihan.pack(fill="x", pady=(0, 8))
        self._muat_daftar_tagihan_pasien()

        self.lbl_pasien_status = ctk.CTkLabel(
            right_col,
            text=pesan,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold"),
            text_color="#f43f5e" if pesan_error else "#0d9488",
            wraplength=380,
            justify="center"
        )
        self.lbl_pasien_status.pack(side="bottom", pady=(6, 0))

        self.frame_detail_nota = ctk.CTkFrame(
            right_col,
            corner_radius=12,
            fg_color="#f8fafc",
            border_width=1,
            border_color="#e2e8f0"
        )
        self.frame_detail_nota.pack(fill="both", expand=True)
        self._render_detail_nota_pasien()

        if nota_aktif:
            self.entry_no_nota.insert(0, DatabaseKlinik.format_no_nota(nota_aktif["no_nota"]))

        self.entry_no_nota.focus()

    def _isi_profil_pasien(self):
        akun = self.user_aktif
        jenis = akun["jenis_pasien"]
        no_kartu = akun.get("no_kartu") or ""

        self._set_entry_readonly(self.entry_id, akun["id_pasien"])
        self._set_entry_readonly(self.entry_nama, akun["nama_pasien"])
        self.combo_jenis.set(jenis)

        self.frame_extra.pack(pady=(4, 0), fill="x")
        if jenis == "Pasien Umum":
            ctk.CTkLabel(
                self.frame_extra,
                text="Upgrade Kepesertaan Pasien:",
                font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
                text_color="#1e293b"
            ).pack(anchor="w", pady=(3, 4))

            frame_upgrade = ctk.CTkFrame(self.frame_extra, fg_color="transparent")
            frame_upgrade.pack(fill="x")

            ctk.CTkButton(
                frame_upgrade,
                text="Daftar BPJS",
                command=lambda: self.proses_upgrade_kepesertaan("Pasien BPJS"),
                fg_color="#f0fdfa",
                hover_color="#ccfbf1",
                text_color="#0f766e",
                border_width=1,
                border_color="#99f6e4",
                corner_radius=10,
                font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
                height=34
            ).pack(side="left", expand=True, fill="x", padx=(0, 5))

            ctk.CTkButton(
                frame_upgrade,
                text="Daftar Asuransi",
                command=lambda: self.proses_upgrade_kepesertaan("Pasien Asuransi"),
                fg_color="#f0fdfa",
                hover_color="#ccfbf1",
                text_color="#0f766e",
                border_width=1,
                border_color="#99f6e4",
                corner_radius=10,
                font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
                height=34
            ).pack(side="right", expand=True, fill="x", padx=(5, 0))
        else:
            lbl_text = "Nomor Kartu BPJS:" if jenis == "Pasien BPJS" else "No. Polis Asuransi:"
            entry_kartu = self._buat_input(self.frame_extra, lbl_text, "", locked=True, height=34)
            self._set_entry_readonly(entry_kartu, no_kartu)

    def _muat_daftar_tagihan_pasien(self):
        daftar = self.db.ambil_transaksi_pasien(self.user_aktif["id_pasien"])
        if not daftar:
            ctk.CTkLabel(
                self.scroll_tagihan,
                text="Belum ada tagihan dari admin.",
                font=ctk.CTkFont(family=self.FONT_MAIN, size=11),
                text_color="#94a3b8"
            ).pack(pady=10)
            return

        for nota in daftar:
            kode = DatabaseKlinik.format_no_nota(nota["no_nota"])
            belum = nota["status"] == "BELUM BAYAR"
            teks = f"{kode}  •  Rp {nota['total_bayar']:,.0f}  •  {nota['status']}"
            ctk.CTkButton(
                self.scroll_tagihan,
                text=teks,
                height=26,
                anchor="w",
                corner_radius=8,
                command=lambda n=nota["no_nota"]: self._cek_nota_pasien(n),
                fg_color="#fff7ed" if belum else "#f0fdfa",
                hover_color="#ffedd5" if belum else "#ccfbf1",
                text_color="#c2410c" if belum else "#0f766e",
                border_width=1,
                border_color="#fed7aa" if belum else "#99f6e4",
                font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold")
            ).pack(fill="x", pady=2, padx=2)

    def _render_detail_nota_pasien(self):
        for w in self.frame_detail_nota.winfo_children():
            w.destroy()

        nota = self.nota_aktif
        if not nota:
            ctk.CTkLabel(
                self.frame_detail_nota,
                text="Masukkan No. Nota atau pilih dari daftar Tagihan Saya\nuntuk melihat rincian biaya dan membayar.",
                font=ctk.CTkFont(family=self.FONT_MAIN, size=11),
                text_color="#64748b",
                justify="center"
            ).pack(expand=True, padx=12, pady=18)
            return

        obj_pasien = self._buat_objek_pasien_dari_nota(nota)
        subtotal = obj_pasien.get_biaya_tindakan() + obj_pasien.get_biaya_obat()
        total = obj_pasien.hitung_tagihan()
        potongan = subtotal - total
        kode = DatabaseKlinik.format_no_nota(nota["no_nota"])
        belum = nota["status"] == "BELUM BAYAR"

        head = ctk.CTkFrame(self.frame_detail_nota, fg_color="transparent")
        head.pack(fill="x", padx=12, pady=(10, 4))

        ctk.CTkLabel(
            head,
            text=f"{kode}  ({nota['jenis_pasien']})",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold"),
            text_color="#0f172a"
        ).pack(side="left")

        ctk.CTkLabel(
            head,
            text=nota["status"],
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11, weight="bold"),
            text_color="#c2410c" if belum else "#0f766e"
        ).pack(side="right")

        ctk.CTkLabel(
            self.frame_detail_nota,
            text=f"Tindakan: Rp {obj_pasien.get_biaya_tindakan():,.0f}   |   "
                 f"Obat: Rp {obj_pasien.get_biaya_obat():,.0f}\n"
                 f"Potongan / Cover: - Rp {potongan:,.0f}",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=11),
            text_color="#334155",
            justify="left"
        ).pack(anchor="w", padx=12, pady=(0, 4))

        ctk.CTkLabel(
            self.frame_detail_nota,
            text=f"Total Bayar: Rp {total:,.0f}",
            font=ctk.CTkFont(family=self.FONT_MAIN, size=14, weight="bold"),
            text_color="#0d9488"
        ).pack(anchor="w", padx=12, pady=(0, 8))

        btn_text = "Bayar & Cetak Nota" if belum else "Cetak Ulang Nota"
        ctk.CTkButton(
            self.frame_detail_nota,
            text=btn_text,
            height=36,
            command=self._bayar_atau_cetak_pasien,
            fg_color="#0d9488",
            hover_color="#0f766e",
            text_color="#ffffff",
            corner_radius=10,
            font=ctk.CTkFont(family=self.FONT_MAIN, size=12, weight="bold")
        ).pack(fill="x", padx=12, pady=(0, 10))

    def _cek_nota_dari_input(self):
        raw = self.entry_no_nota.get().strip()
        if not raw:
            self.lbl_pasien_status.configure(text="Masukkan No. Nota terlebih dahulu!", text_color="#f43f5e")
            return
        self._cek_nota_pasien(raw)

    def _cek_nota_pasien(self, input_nota):
        no_nota = DatabaseKlinik.parse_no_nota(input_nota)
        if no_nota is None:
            self.lbl_pasien_status.configure(
                text="Format No. Nota tidak valid! Contoh: NOTA-001 atau 1",
                text_color="#f43f5e"
            )
            return

        nota = self.db.ambil_transaksi_by_nota(no_nota)
        if not nota:
            self.tampilkan_pasien(
                pesan=f"No. Nota {DatabaseKlinik.format_no_nota(no_nota)} tidak ditemukan!",
                pesan_error=True,
                nota_aktif=None
            )
            return

        if nota["id_pasien"] != self.user_aktif["id_pasien"]:
            self.tampilkan_pasien(
                pesan="Akses ditolak! No. Nota tersebut bukan milik akun Anda.",
                pesan_error=True,
                nota_aktif=None
            )
            return

        kode = DatabaseKlinik.format_no_nota(nota["no_nota"])
        self.tampilkan_pasien(
            pesan=f"Detail {kode} berhasil dimuat.",
            pesan_error=False,
            nota_aktif=nota
        )

    def _bayar_atau_cetak_pasien(self):
        if not self.nota_aktif:
            return

        no_nota = self.nota_aktif["no_nota"]
        kode = DatabaseKlinik.format_no_nota(no_nota)

        if self.nota_aktif["status"] == "BELUM BAYAR":
            self.db.bayar_transaksi(no_nota, self.user_aktif["id_pasien"])
            nota_terbaru = self.db.ambil_transaksi_by_nota(no_nota)
            obj_pasien = self._buat_objek_pasien_dari_nota(nota_terbaru)
            self.tampilkan_pasien(
                pesan=f"Pembayaran {kode} berhasil! Status kini LUNAS.",
                pesan_error=False,
                nota_aktif=nota_terbaru
            )
            buat_nota_html(obj_pasien, no_nota=no_nota, status=nota_terbaru["status"])
        else:
            obj_pasien = self._buat_objek_pasien_dari_nota(self.nota_aktif)
            buat_nota_html(obj_pasien, no_nota=no_nota, status=self.nota_aktif["status"])
            self.lbl_pasien_status.configure(
                text=f"Mencetak ulang {kode} (LUNAS).",
                text_color="#0d9488"
            )

    def proses_upgrade_kepesertaan(self, jenis_baru):
        no_nota_temp = self.entry_no_nota.get()
        akun_terbaru = self.db.upgrade_kepesertaan(self.user_aktif["id_pasien"], jenis_baru)
        if akun_terbaru:
            self.user_aktif = akun_terbaru
            label_nomor = "No. BPJS" if jenis_baru == "Pasien BPJS" else "No. Polis"
            self.tampilkan_pasien(
                pesan=f"Berhasil daftar {jenis_baru} ({label_nomor}: {akun_terbaru['no_kartu']}). Berlaku untuk tagihan berikutnya.",
                pesan_error=False,
                nota_aktif=self.nota_aktif
            )
            if no_nota_temp and not self.entry_no_nota.get():
                self.entry_no_nota.insert(0, no_nota_temp)


if __name__ == "__main__":
    app = AppKlinik()
    app.mainloop()