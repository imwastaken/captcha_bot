from handlers.start import router as start_router
from handlers.captcha import router as captcha_router
from handlers.profile import router as profile_router
from handlers.balance import router as balance_router
from handlers.ad import router as ad_router
from handlers.admin import router as admin_router

routers = [
    start_router,
    captcha_router,
    profile_router,
    balance_router,
    ad_router,
    admin_router
]
