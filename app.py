#!/usr/bin/env python3
# QRコード生成ツール（Flask + qrcode + Pillow）

import os
import io
import base64
from flask import Flask, request, render_template
import qrcode
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H

app = Flask(__name__)

# 誤り訂正レベル対応
ERROR_MAP = {
    "L": ERROR_CORRECT_L,
    "M": ERROR_CORRECT_M,
    "Q": ERROR_CORRECT_Q,
    "H": ERROR_CORRECT_H
}

MAX_TEXT = 500
MAX_SIZE = 1024


def create_qr(text, size, border, level):
    """QRコードをインメモリで生成してBase64に変換"""
    qr = qrcode.QRCode(
        error_correction=ERROR_MAP[level],
        border=border,
        box_size=10
    )
    qr.add_data(text)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    img = img.resize((size, size))

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    b64 = base64.b64encode(buffer.read()).decode("utf-8")
    return f"data:image/png;base64,{b64}"


@app.route("/", methods=["GET", "POST"])
def index():
    result_img = ""
    error = ""

    text = ""
    size = 300
    border = 4
    level = "M"

    if request.method == "POST":
        try:
            text = request.form.get("text", "").strip()
            size = int(request.form.get("size", 300))
            border = int(request.form.get("border", 4))
            level = request.form.get("level", "M")

            if not text:
                raise ValueError("テキストを入力してください")

            if len(text) > MAX_TEXT:
                raise ValueError(f"文字数は{MAX_TEXT}文字以内にしてください")

            if size > MAX_SIZE:
                raise ValueError(f"画像サイズは{MAX_SIZE}px以下にしてください")

            if level not in ERROR_MAP:
                level = "M"

            result_img = create_qr(text, size, border, level)

        except Exception as e:
            error = str(e)

    return render_template(
        "index.html",
        result_img=result_img,
        error=error,
        text=text,
        size=size,
        border=border,
        level=level,
        MAX_SIZE=MAX_SIZE
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    debug = os.environ.get("DEBUG", "False").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug)