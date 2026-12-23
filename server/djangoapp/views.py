import json
import logging
from .models import CarMake, CarModel
from .populate import initiate

from django.http import JsonResponse
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.db import IntegrityError
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST, require_GET

logger = logging.getLogger(__name__)


@csrf_exempt
@require_POST
def login_user(request):
    try:
        data = json.loads(request.body)
        username = data["userName"]
        password = data["password"]
    except (ValueError, KeyError, TypeError):
        return JsonResponse({"error": "Invalid request"}, status=400)

    user = authenticate(request, username=username, password=password)

    if user is not None:
        login(request, user)
        return JsonResponse({
            "userName": username,
            "status": "Authenticated"
        })

    return JsonResponse({
        "userName": username,
        "error": "Invalid credentials"
    }, status=401)


@require_GET
def logout_request(request):
    logout(request)
    return JsonResponse({"userName": ""})


@csrf_exempt
@require_POST
def registration(request):
    try:
        data = json.loads(request.body)
        username = data["userName"].strip()
        password = data["password"]
        first_name = data["firstName"]
        last_name = data["lastName"]
        email = data["email"]
    except (ValueError, KeyError, TypeError, AttributeError):
        return JsonResponse({"error": "Invalid request"}, status=400)

    if not all([username, password, first_name, last_name, email]):
        return JsonResponse({"error": "All fields are required"}, status=400)

    try:
        user = User.objects.create_user(
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
            email=email
        )
    except IntegrityError:
        return JsonResponse({"error": "Already Registered"}, status=409)

    login(request, user)

    return JsonResponse({
        "userName": username,
        "status": "Authenticated"
    })


@require_GET
def get_cars(request):
    if not CarModel.objects.exists():
        initiate()

    car_models = CarModel.objects.select_related('car_make')

    cars = [
        {
            "CarModel": car_model.name,
            "CarMake": car_model.car_make.name
        }
        for car_model in car_models
    ]

    return JsonResponse({"CarModels": cars})


from .restapis import (
    get_request,
    analyze_review_sentiments,
    post_review
)
from requests.exceptions import RequestException


@require_GET
def get_dealerships(request, state="All"):
    endpoint = "/fetchDealers"

    if state != "All":
        endpoint += "/" + state

    try:
        dealerships = get_request(endpoint)
        return JsonResponse({
            "status": 200,
            "dealers": dealerships
        })
    except (RequestException, ValueError):
        return JsonResponse({
            "status": 502,
            "message": "Backend unavailable"
        }, status=502)


@require_GET
def get_dealer_details(request, dealer_id):
    try:
        dealer = get_request(f"/fetchDealer/{dealer_id}")
        return JsonResponse({
            "status": 200,
            "dealer": dealer
        })
    except (RequestException, ValueError):
        return JsonResponse({
            "status": 502,
            "message": "Backend unavailable"
        }, status=502)


@require_GET
def get_dealer_reviews(request, dealer_id):
    try:
        reviews = get_request(
            f"/fetchReviews/dealer/{dealer_id}"
        )

        for review in reviews:
            sentiment = analyze_review_sentiments(
                review["review"]
            )
            review["sentiment"] = sentiment["sentiment"]

        return JsonResponse({
            "status": 200,
            "reviews": reviews
        })
    except (RequestException, ValueError, KeyError):
        return JsonResponse({
            "status": 502,
            "message": "Review service unavailable"
        }, status=502)


@csrf_exempt
@require_POST
def add_review(request):
    if not request.user.is_authenticated:
        return JsonResponse({
            "status": 403,
            "message": "Unauthorized"
        }, status=403)

    try:
        data = json.loads(request.body)
        response = post_review(data)

        return JsonResponse({
            "status": 200,
            "message": "Review added successfully"
        })
    except (ValueError, TypeError):
        return JsonResponse({
            "status": 400,
            "message": "Invalid review data"
        }, status=400)
    except RequestException:
        return JsonResponse({
            "status": 502,
            "message": "Error in posting review"
        }, status=502)
