from flask import Flask, render_template, request
import difflib
import logging
import sys
sys.path.append('apptools/src')
from apptools.src.logger import log, logger


if __name__ == '__main__':
    logger.setLevel(logging.DEBUG)


app = Flask(__name__)
log(logger.info, 'Server started')


@app.route("/", methods=["GET", "POST"])
def index():
    log(logger.debug, sys._getframe().f_code.co_name)
    user_ip = "->".join(request.access_route)
    log(logger.info, 'Site visited', f'{user_ip=}')
    diff_html = ""
    text1 = text2 = ""
    if request.method == "POST":
        text1 = request.form["text1"]
        text2 = request.form["text2"]
        diff = difflib.HtmlDiff().make_table(
            text1.splitlines(), text2.splitlines(),
            "Text 1", "Text 2"
        )
        diff_html = diff
    return render_template("index.html", diff=diff_html, text1=text1, text2=text2)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)

