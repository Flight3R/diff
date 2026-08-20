from flask import Flask, render_template, request
import difflib
from html import escape
import logging
import sys

from apptools.logger import *

if __name__ == '__main__':
    logger.setLevel(logging.DEBUG)


app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
log(logger.info, 'Server started')


def comparison_input(text_field, file_field, default_label):
    """Return text and a safe display label, preferring an uploaded file."""
    uploaded_file = request.files.get(file_field)
    if not uploaded_file or not uploaded_file.filename:
        return request.form.get(text_field, ""), default_label

    filename = uploaded_file.filename.replace("\\", "/").rsplit("/", 1)[-1]
    try:
        contents = uploaded_file.read().decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise ValueError(
            f'File "{filename}" is not a UTF-8 text file.'
        ) from error

    return contents, filename


@app.route("/", methods=["GET", "POST"])
def index():
    log(logger.debug, sys._getframe().f_code.co_name)
    user_ip = "->".join(request.access_route)
    log(logger.info, 'Site visited', f'{user_ip=}')
    diff_html = ""
    text1 = text2 = ""
    error = ""
    if request.method == "POST":
        try:
            text1, label1 = comparison_input("text1", "file1", "Text 1")
            text2, label2 = comparison_input("text2", "file2", "Text 2")
            diff_html = difflib.HtmlDiff().make_table(
                text1.splitlines(), text2.splitlines(),
                escape(label1), escape(label2)
            )
        except ValueError as upload_error:
            error = str(upload_error)
            text1 = request.form.get("text1", "")
            text2 = request.form.get("text2", "")

    return render_template(
        "index.html", diff=diff_html, text1=text1, text2=text2, error=error
    )


@app.errorhandler(413)
def upload_too_large(_error):
    return render_template(
        "index.html",
        diff="",
        text1="",
        text2="",
        error="The uploaded files are too large (16 MB combined maximum).",
    ), 413


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
