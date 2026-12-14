"""控制層 (Control)：負責處理 UI 傳來的請求、向 Entity 取資料、整理結果。
對應分析階段 SD 圖中的 CategoryControl / SearchControl / ProductControl。"""
from database import ProductData, ReviewData, MemberData


class LoginControl:
    """UC3 登入會員"""

    def __init__(self):
        self.memberData = MemberData()

    def login(self, email, password):                  # login(email, password)
        email = (email or "").strip().lower()
        ok = self.memberData.checkAccount(email, password or "")  # ok = checkAccount(email, password)
        if ok:                                         # 2(a) ok = true
            return {"ok": True, "email": email, "resultText": "登入成功"}
        return {"ok": False, "email": None, "resultText": "帳號或密碼錯誤"}  # 2(b)


class CategoryControl:
    """UC5 瀏覽商品分類"""

    def __init__(self):
        self.productData = ProductData()

    def browse(self, category):                       # browse(category)
        lst = self.productData.getCategory(category)  # list = getCategory(category)
        if lst:                                       # 2(a) 有商品
            return {"resultList": lst, "resultText": None}
        return {"resultList": [], "resultText": "此分類目前沒有商品"}  # 2(b)

    def categories(self):
        return self.productData.getCategories()


class SearchControl:
    """UC6 搜尋商品"""

    def __init__(self):
        self.productData = ProductData()

    def searchProduct(self, keyword):                 # searchProduct(keyword)
        keyword = (keyword or "").strip()
        if not keyword:
            return {"resultList": [], "resultText": "請輸入商品關鍵字"}
        lst = self.productData.findByKeyword(keyword) # list = findByKeyword(keyword)
        if lst:                                       # 2(a)
            return {"resultList": lst, "resultText": None}
        return {"resultList": [], "resultText": "查無符合的商品"}  # 2(b)


class ProductControl:
    """UC7 查看商品詳細資訊"""

    def __init__(self):
        self.productData = ProductData()
        self.reviewData = ReviewData()

    def openDetail(self, productid):                  # openDetail(productid)
        info = self.productData.getProduct(productid) # info = getProduct(productid)
        if info is None:
            return None
        reviews = self.reviewData.getReviews(productid)  # reviews = getReviews(productid)
        inStock = self.checkStock(info)               # inStock = checkStock(info)
        avg = round(sum(r["rating"] for r in reviews) / len(reviews), 1) if reviews else None
        return {"info": info, "reviews": reviews, "inStock": inStock, "avg": avg}

    @staticmethod
    def checkStock(info):
        return info["stock"] > 0
