import os
import time
import json
import unidecode
import requests
from urllib.parse import urljoin
from uuid import uuid4
from authorizer import Signer
from dotenv import load_dotenv

load_dotenv()

API_KEY = 'eql2BfPm269AqXSlCUHW59EgbmHXUWy75z5qV13l'
ACCOUNT_ID = '81a05e3a-f1be-48b1-a3c4-d273c9360e14'
PRIVATE_KEY_PEM = '-----BEGIN PRIVATE KEY-----\nMIIEvgIBADANBgkqhkiG9w0BAQEFAASCBKgwggSkAgEAAoIBAQDS4WEVFxmReUk4\nV094hL8JO1k95BkwKK3c2nVMQZFdh6U3SNxErIPVJOEUm1nbKNpcQmmJYmSdSPmw\n7DtAjJp92Tdjq0p3sOCrYS2NZVm8SZg4pI/4ZHIKjosB3eafsHSoNaUVYFqBXVE7\nyd2LFi6NZMXN9V/DG0a9Y0E6KLq/Es1tSh3lSPV2B9UclezHHzoLUE/CJp6TyBem\nC6aAifOrCwSzCGtF4NpvEnUs1rzVfULO8gd9g4dL4afWZGOk3dYvilA9RvlXQexM\nuJ45G58UHVEflIwzPra6FOD80BjvyOTYS+mC8zYu08nkrpLhBB4c7Y9KRKUcP+wZ\ngXqoGvYLAgMBAAECggEALUyYzC0AIw3Iur+WpK7vUo5bJz5eYsf6QRz0YYMcNNk0\nlmGiX2Ynk5uudfzBGqD19yeVABwQvPC2Ilk8iSsq7KnCijh7cKagPHBNlrgUxKuS\ndWh0PMlm7fmcxrPiHJ+ND60mXycpiex/zLYaTwxex6TEEPAKuCCd24T8t/+TzgNZ\ntfnnzGW5FkXf3rP8jMnqphkBt9gkVjOudH3Ho9zUZd+ItTI3RTC5n2bhuVroZ+N4\n0f1Q2X2wDOY7kPYtagkTQ6slqnGpAhA+B55z4HuCQbqarg7VAl5iQq1XBu3QbjHH\nzIttjddLO2WxnQIEuhGZAj0/kYcAFmFoCtUznHIFUQKBgQD/PnwerQSjHPpM6Dox\nT8N7xja1kTnJCdg20Ebvq5BIx9P2BJlII6mqmJEOUOsv3tW4XySXc9UXpJu1bppe\n+aAWTqde6lPZjyvL5Uk07LwYTj45OVFFvRw69Vho5eqaiQnyumz+PtYIBYV+g8dv\nJ5wHoFVNGdDmwSMJRSuHnqucHwKBgQDTgUJ9hexIPMbdZ/fgjF79g9erRNuXj2Rb\nB/P9wfIia0Whc90SV5GVvbFaDY1Sy5iUjpq5alcDjf3kTxlw3LrxlMJU+2LJTTW6\nuCpIjKXi+1FkoCcR7E7Xi0fgR/qiu88FWZDn+EUFYR14GXHkL7VaGWmQg3jE/H2L\n8KT4f6PolQKBgQDEUGTamyxj4FfLaxnG75hkzJErmSUesQmxLwRANm5k6/zkzaiv\nSW6nnWyD3EznprYudk8Ihbix1JNGOmlU/x3XymsEn6oaPPnses+Rezs4XoWRMbqG\nrurVlfqHw75rWVdjb2uBKQcpaEXChsyPe6GQZAr3oBGCSa4O5TqTtsA69QKBgAsE\nksgjL9nbgKiL//esmE4wjg2X+rB8gcfUNDul3M06NVhhxsRr12OrjA+a4R/NB1fF\nzf2Wso222eEI1dRxSzPGghEXP2ApK4FckqdQ3FtkqCrLxP1ECB9mXAos9buAeRpY\nPho3brEHDBfzi2FNsu7MoBktIB9y379oe8+OJqW5AoGBAJP4ZBchNyzaVOf09Wb/\nnUKGKMXzd6iBbfQ+WjkKmSxB1ctfFI1CQg+pSwbS3OOJD2HU9di8zG9krMLu4JfG\ntKSpxdtUiMfQ0JOy9iLCYgvV7vGdBVRsSg3yFWaSHm0HpjD0HOpvD6LTSP1EPshI\ngye+YQp6ACy9wsFo23jVSZ5e\n-----END PRIVATE KEY-----\n'

WEBHOOK_URL='*'
MCC=5992
REDIRECT_URL="https://flowerburo.kg/cart/success"
BASE_URL = "https://api.acquiring.averspay.kg"
HOST = "api.acquiring.averspay.kg"


class FinikClient:

    def __init__(self):
        if not API_KEY or not PRIVATE_KEY_PEM:
            raise ValueError("FINIK_API_KEY и FINIK_PRIVATE_PEM должны быть заданы")

    def create_payment(self, amount: int, name_en: str) -> dict:
        timestamp = str(int(time.time() * 1000))
        payment_id = str(uuid4())
        description = "description"
        body_for_sign = {
            "Amount": amount,
            "CardType": "FINIK_QR",
            "PaymentId": payment_id,
            "RedirectUrl": REDIRECT_URL,
            "Data": {
                "accountId": ACCOUNT_ID,
                "merchantCategoryCode": MCC,
                "name_en": name_en,
                "description": description,
                "webhookUrl": WEBHOOK_URL,
            },
        }

        request_data_for_sign = {
            "http_method": "POST",
            "path": "/v1/payment",
            "headers": {
                "Host": HOST,
                "x-api-key": API_KEY,
                "x-api-timestamp": timestamp,
            },
            "query_string_parameters": None,
            "body": body_for_sign,
        }

        signature = Signer(**request_data_for_sign).sign(PRIVATE_KEY_PEM)

        body_for_request = body_for_sign

        url = urljoin(BASE_URL, "/v1/payment")
        resp = requests.post(
            url,
            headers={
                "content-type": "application/json",
                "x-api-key": API_KEY,
                "x-api-timestamp": timestamp,
                "signature": signature,
            },
            data=json.dumps(body_for_request, separators=(",", ":"), ensure_ascii=True),
            allow_redirects=False,
        )

        if resp.status_code in (301, 302, 303, 307, 308):
            return {
                "payment_url": resp.headers.get("Location"),
            }
        elif resp.status_code == 201:
            result = resp.json()
            result["description"] = description
            return result
        else:
            raise Exception(f"Finik error {resp.status_code}: {resp.text}")
