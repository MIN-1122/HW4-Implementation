"""介面層 (Boundary/UI) + 程式進入點
執行方式： python app.py   然後打開 http://127.0.0.1:5000
UC5 瀏覽商品分類 / UC6 搜尋商品 / UC7 查看商品詳細資訊"""
import os

from flask import (Flask, render_template, request, abort, session,
                   redirect, url_for, flash)

from database import init_db
from controls import LoginControl, CategoryControl, SearchControl, ProductControl

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")  # session 加密用
init_db()

loginControl = LoginControl()
categoryControl = CategoryControl()
searchControl = SearchControl()
productControl = ProductControl()


@app.context_processor
def inject_user():
    """讓所有頁面都能顯示目前登入的會員"""
    return {"current_user": session.get("email")}


@app.route("/login", methods=["GET", "POST"])
def login_page():
    """UC3 LoginUI：open(loginPage) -> input(email,password) -> submit(email,password)"""
    if request.method == "POST":
        email = request.form.get("email", "")
        result = loginControl.login(email, request.form.get("password", ""))  # login(email, password)
        if result["ok"]:
            session["email"] = result["email"]
            flash(result["resultText"], "ok")          # show(result.Text) 「登入成功」
            return redirect(url_for("home"))           # redirect(homePage)
        return render_template("login.html", email=email, error=result["resultText"]), 401  # 「帳號或密碼錯誤」
    return render_template("login.html", email="", error=None)


@app.route("/logout")
def logout():
    session.pop("email", None)
    flash("已登出", "ok")
    return redirect(url_for("home"))


@app.route("/")
def home():
    """首頁：顯示分類入口 (UC5 的 open(categoryPage))"""
    return render_template("category.html", categories=categoryControl.categories(),
                           selected=None, result=None)


@app.route("/category/<name>")
def category_page(name):
    """UC5 CategoryUI：select(categoryPage)"""
    result = categoryControl.browse(name)
    return render_template("category.html", categories=categoryControl.categories(),
                           selected=name, result=result)


@app.route("/search")
def search_page():
    """UC6 SearchUI：input(keyword) -> submit(keyword)"""
    keyword = request.args.get("q", "")
    result = searchControl.searchProduct(keyword) if "q" in request.args else None
    return render_template("search.html", keyword=keyword, result=result)


@app.route("/product/<int:productid>")
def product_detail(productid):
    """UC7 ProductDetailUI：select(productid)"""
    result = productControl.openDetail(productid)
    if result is None:
        abort(404)
    return render_template("detail.html", r=result, back=request.args.get("back"))


@app.errorhandler(404)
def not_found(_):
    return render_template("base.html", notfound=True), 404

'''
if __name__ == "__main__":
    app.run(debug=True)
'''
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
