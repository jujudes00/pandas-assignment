# cmd 설치 : pip install fastapi uvicorn python-multipart

from fastapi import FastAPI, Form, HTTPException
from pydantic import BaseModel

app = FastAPI()

products = [
    {"id": 1, "name": "키보드", "price": 35000, "stock": 10},
    {"id": 2, "name": "마우스", "price": 20000, "stock": 15},
    {"id": 3, "name": "모니터", "price": 250000, "stock": 5},
    {"id": 4, "name": "책상", "price": 150000, "stock": 3},
    {"id": 5, "name": "의자", "price": 80000, "stock": 8}
]

# cmd 읽어오기 : uvicorn report1211:app --reload


# 문제 1. 상품 목록 조회
# - GET /products
# - 요청 방식: Query String
# - `size`를 전달하지 않으면 전체 상품을 반환합니다.
# - `size`를 전달하면 앞에서부터 해당 개수만큼 반환합니다.
# - `size`가 전체 상품 개수보다 크면 전체 상품을 반환합니다.
# - `size`가 0 이하이면 400으로 응답합니다.


@app.get("/products")
def get_products(size: int | None = None):
    if size is None:
        result = products
    elif size <= 0:
        raise HTTPException(status_code=400, detail="size는 1 이상이어야 합니다.")
    else:
        result = products[:size]

    return {"count": len(result), "products": result}


# 문제 2. 상품 상세 조회
# - GET /products/{product_id}
# - 상품 번호는 정수로 전달받습니다.
# - 상품이 존재하면 해당 상품의 딕셔너리를 반환합니다.
# - 상품이 존재하지 않으면 404로 응답합니다.


@app.get("/products/{product_id}")
def get_product(product_id: int):
    for product in products:
        if product["id"] == product_id:
            return product

    raise HTTPException(status_code=404, detail="상품을 찾을 수 없습니다.")


# 문제 3. 상품 등록
# - POST /products
# - `BaseModel`을 상속받는 클래스를 사용합니다.
# - 상품 번호는 서버에서 자동으로 생성합니다.
# - 상품 이름은 빈 문자열 또는 공백일 수 없습니다.
# - 가격은 0보다 커야 합니다.
# - 재고는 0 이상이어야 합니다.
# - 동일한 이름의 상품은 중복 등록할 수 없습니다.
# - 등록에 성공하면 201로 응답하고 등록된 상품 정보를 반환합니다.
# - 등록에 실패하면 상품을 추가하지 않습니다.


class Product(BaseModel):
    name: str
    price: int
    stock: int


@app.post("/products", status_code=201)
def create_product(p: Product):
    name = p.name.strip()

    if name == "":
        raise HTTPException(status_code=400, detail="상품 이름을 입력하세요.")
    if p.price <= 0:
        raise HTTPException(status_code=400, detail="가격은 0보다 커야 합니다.")
    if p.stock < 0:
        raise HTTPException(status_code=400, detail="재고는 0 이상이어야 합니다.")

    for product in products:
        if product["name"] == name:
            raise HTTPException(status_code=409, detail="이미 등록된 상품입니다.")

    new_product = {
        "id": len(products) + 1,
        "name": name,
        "price": p.price,
        "stock": p.stock
    }
    products.append(new_product)
    return new_product


# 문제 4. 상품 주문
# - POST /orders
# - 주문 수량은 1 이상이어야 합니다.
# - 주문자 이름은 공백만 입력할 수 없습니다.
# - 존재하는 상품만 주문할 수 있습니다.
# - 재고보다 많은 수량을 주문할 수 없습니다.
# - 주문에 성공하면 총 주문 금액을 계산하고 재고를 감소시킵니다.
# - 주문에 실패하면 재고가 변경되면 안 됩니다.


@app.post("/orders")
def create_order(product_id: int = Form(...),
                 quantity: int = Form(...),
                 customer: str = Form(...)):
    if quantity < 1:
        raise HTTPException(status_code=400, detail="주문 수량은 1 이상이어야 합니다.")

    customer = customer.strip()
    if customer == "":
        raise HTTPException(status_code=400, detail="주문자 이름을 입력하세요.")

    for product in products:
        if product["id"] == product_id:
            if quantity > product["stock"]:
                raise HTTPException(status_code=400, detail="재고가 부족합니다.")

            total_price = product["price"] * quantity
            product["stock"] = product["stock"] - quantity

            return {
                "message": "주문이 완료되었습니다.",
                "customer": customer,
                "product_id": product_id,
                "product_name": product["name"],
                "quantity": quantity,
                "total_price": total_price,
                "remaining_stock": product["stock"]
            }

    raise HTTPException(status_code=404, detail="상품을 찾을 수 없습니다.")
