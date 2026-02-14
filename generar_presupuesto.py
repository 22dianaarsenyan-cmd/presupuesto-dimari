from datetime import datetime
from pathlib import Path

OUTPUT_FILE = Path("Presupuesto_Reformas_Dimari_Juan_Perez.pdf")


def escape_pdf_text(value: str) -> str:
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def add_text(lines, x, y, text, size=12, font="F1"):
    safe = escape_pdf_text(text)
    lines.append(f"BT /{font} {size} Tf {x} {y} Td ({safe}) Tj ET")


def main() -> None:
    fecha = datetime.now().strftime("%d/%m/%Y")
    base = 4500.00
    iva = round(base * 0.21, 2)
    total = round(base + iva, 2)

    content = []

    # Header and logo area
    content.append("0.14 0.19 0.31 rg 40 760 120 50 re f")
    add_text(content, 52, 790, "DIMARI", size=16)
    add_text(content, 51, 772, "REFORMAS", size=10)

    add_text(content, 180, 800, "PRESUPUESTO", size=26)
    add_text(content, 180, 778, "Reformas Dimari", size=14)
    add_text(content, 180, 760, f"Fecha: {fecha}", size=11)

    # Company box
    content.append("0.92 0.94 0.98 rg 40 690 250 60 re f")
    content.append("0.14 0.19 0.31 RG 1 w 40 690 250 60 re S")
    add_text(content, 50, 732, "Datos empresa", size=12)
    add_text(content, 50, 716, "Reformas Dimari", size=10)
    add_text(content, 50, 702, "Telefono: 656 516 180", size=10)
    add_text(content, 50, 688, "Web: https://reformasdimari.com", size=10)
    add_text(content, 50, 674, "Direccion: Barcelona", size=10)

    # Client box
    content.append("0.95 0.95 0.95 rg 320 690 235 60 re f")
    content.append("0.14 0.19 0.31 RG 1 w 320 690 235 60 re S")
    add_text(content, 330, 732, "Cliente", size=12)
    add_text(content, 330, 716, "Juan Perez", size=10)
    add_text(content, 330, 702, "Calle Ejemplo 123, Barcelona", size=10)
    add_text(content, 330, 688, "Telefono: 600000000", size=10)

    # Services table header
    content.append("0.14 0.19 0.31 rg 40 620 515 24 re f")
    add_text(content, 52, 627, "Concepto", size=11)
    add_text(content, 470, 627, "Importe", size=11)

    items = [
        "Reforma de bano completa",
        "Alicatado paredes y suelo",
        "Instalacion fontaneria",
        "Instalacion electricidad",
        "Colocacion plato de ducha y sanitarios",
    ]

    y = 596
    for item in items:
        content.append(f"0 0 0 RG 0.6 w 40 {y-8} 515 24 re S")
        add_text(content, 52, y, f"- {item}", size=10)
        y -= 24

    # Totals
    content.append("0.94 0.94 0.94 rg 320 430 235 90 re f")
    content.append("0 0 0 RG 1 w 320 430 235 90 re S")
    add_text(content, 332, 500, f"Base imponible: {base:,.2f} EUR", size=11)
    add_text(content, 332, 482, f"IVA (21%): {iva:,.2f} EUR", size=11)
    add_text(content, 332, 460, f"TOTAL: {total:,.2f} EUR", size=13)

    # Notes and signature
    add_text(content, 40, 400, "Condiciones:", size=11)
    add_text(content, 40, 384, "- Validez del presupuesto: 30 dias.", size=10)
    add_text(content, 40, 370, "- Forma de pago: 40% inicio, 40% durante obra, 20% final.", size=10)
    add_text(content, 40, 356, "- Plazo estimado de ejecucion: 10-12 dias laborables.", size=10)

    add_text(content, 40, 290, "Firma cliente:", size=11)
    content.append("0 0 0 RG 1 w 130 285 m 300 285 l S")

    add_text(content, 350, 290, "Firma Reformas Dimari:", size=11)
    content.append("0 0 0 RG 1 w 470 285 m 550 285 l S")

    add_text(content, 40, 40, "Gracias por confiar en Reformas Dimari.", size=10)

    stream = "\n".join(content).encode("latin-1")

    objects = []

    def obj(data: bytes):
        objects.append(data)

    obj(b"<< /Type /Catalog /Pages 2 0 R >>")
    obj(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    obj(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>")
    obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    obj(f"<< /Length {len(stream)} >>\nstream\n".encode("latin-1") + stream + b"\nendstream")

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]

    for index, data in enumerate(objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n".encode("ascii"))
        pdf.extend(data)
        pdf.extend(b"\nendobj\n")

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))

    pdf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )

    OUTPUT_FILE.write_bytes(pdf)
    print(f"PDF generado en: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
