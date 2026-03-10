from fastapi import FastAPI, status, Request, Query, Path, Body, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from schemas import PerevalIn, StatusPatch
from db import DB, Pereval, User, PerevalImage

db = DB()
app = FastAPI()

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    for err in exc.errors():
        # Ошибка по status и либо тип - literal_error, либо текст промахнулся по допустимым
        if (
            "status" in str(err.get("loc", ""))
            and (
                err.get("type", "") == "literal_error"
                or "should be" in err.get("msg", "")
                or "allowed" in err.get("msg", "")
            )
        ):
            return JSONResponse(
                status_code=400,
                content={
                    "status": 400,
                    "message": "Недопустимый статус"
                },
            )
    # Все остальные ошибки — нехватка или отсутствие полей
    return JSONResponse(
        status_code=400,
        content={
            "status": 400,
            "message": "Не все поля заполнены"
        },
    )

@app.post('/submitData')
def submit_data(pereval: PerevalIn):
    user_info = {
        "name": pereval.user.name,
        "email": pereval.user.email,
        "phone": pereval.user.phone
    }
    pereval_info = {
        "title": pereval.title,
        "latitude": pereval.latitude,
        "longitude": pereval.longitude,
        "height": pereval.height
    }
    images_list = [img.dict() for img in pereval.images]
    inserted_id, error = db.add_pereval(user_info, pereval_info, images_list)
    if error:
        return JSONResponse(
            status_code=500,
            content={"status": 500, "message": str(error)}
        )
    return {
        "status": 200,
        "message": "Отправлено успешно",
        "id": inserted_id
    }


@app.get('/submitData/{pereval_id}')
def get_pereval(pereval_id: int = Path(..., gt=0)):
    sess = db.Session()
    pereval = sess.query(Pereval).filter_by(id=pereval_id).first()
    if not pereval:
        sess.close()
        raise HTTPException(status_code=404, detail="Not found")
    result = {
        "id": pereval.id,
        "title": pereval.title,
        "latitude": pereval.latitude,
        "longitude": pereval.longitude,
        "height": pereval.height,
        "status": pereval.status,
        "user": {
            "name": pereval.user.name,
            "email": pereval.user.email,
            "phone": pereval.user.phone
        },
        "images": [
            {"img_url": img.img_url, "title": img.title or ""}
            for img in pereval.images
        ]
    }
    sess.close()
    return result

@app.patch("/submitData/{pereval_id}")
def patch_pereval(
    pereval_id: int = Path(..., gt=0),
    req: PerevalIn = Body(...)
):
    sess = db.Session()
    pereval = sess.query(Pereval).filter_by(id=pereval_id).first()
    if not pereval:
        sess.close()
        return {"state": 0, "message": "Перевал не найден"}
    if pereval.status != "new":
        sess.close()
        return {"state": 0, "message": "Нельзя редактировать, статус не new"}

    pereval.title = req.title
    pereval.latitude = req.latitude
    pereval.longitude = req.longitude
    pereval.height = req.height

    sess.query(PerevalImage).filter_by(pereval_id=pereval.id).delete()
    for img in req.images:
        sess.add(PerevalImage(
            pereval_id=pereval.id, img_url=img.img_url, title=img.title
        ))
    try:
        sess.commit()
        state = 1
        message = "Изменено"
    except Exception as e:
        sess.rollback()
        state = 0
        message = str(e)
    finally:
        sess.close()
    return {"state": state, "message": message}

@app.get("/submitData/")
def get_user_perevals(user__email: str = Query(...)):
    sess = db.Session()
    user = sess.query(User).filter_by(email=user__email).first()
    if not user:
        sess.close()
        return []
    perevals = sess.query(Pereval).filter_by(user_id=user.id).all()
    result = []
    for p in perevals:
        result.append({
            "id": p.id,
            "title": p.title,
            "latitude": p.latitude,
            "longitude": p.longitude,
            "height": p.height,
            "status": p.status,
            "images": [
                {"img_url": img.img_url, "title": img.title or ""}
                for img in p.images
            ]
        })
    sess.close()
    return result

@app.patch("/submitData/{pereval_id}/status")
def patch_status(pereval_id: int, patch: StatusPatch):
    sess = db.Session()
    pereval = sess.query(Pereval).filter_by(id=pereval_id).first()
    if not pereval:
        sess.close()
        return {"state": 0, "message": "Перевал не найден"}
    try:
        pereval.status = patch.status
        sess.commit()
        result = {"state": 1, "message": "Статус изменён"}
    except Exception as e:
        sess.rollback()
        result = {"state": 0, "message": str(e)}
    finally:
        sess.close()
    return result
