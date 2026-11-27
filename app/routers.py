from fastapi import APIRouter
from controller import (
    profile_controller,
    body_profile_controller,
    seller_controller,
    category_controller,
    look_bulk_controller,
    look_controller,
    feed_controller,
    swipe_controller,
    wardrobe_controller,
    report_controller,
    cart_controller,
    cart_items_controller,
    upload_controller,
    log_controller,
    order_controller,
    inventory_controller,
    admin_controller,
    agent_generator_photo
)

router = APIRouter()

router.include_router(profile_controller.router)
router.include_router(body_profile_controller.router)
router.include_router(seller_controller.router)
router.include_router(category_controller.router)
# antes do look_controller: /looks/export não pode cair em /looks/{look_id}
router.include_router(look_bulk_controller.router)
router.include_router(look_controller.router)
router.include_router(feed_controller.router)
router.include_router(swipe_controller.router)
router.include_router(wardrobe_controller.router)
router.include_router(report_controller.router)
router.include_router(cart_controller.router)
router.include_router(cart_items_controller.router)
router.include_router(upload_controller.router)
router.include_router(log_controller.router)
router.include_router(order_controller.router)
router.include_router(inventory_controller.router)
router.include_router(admin_controller.router)
router.include_router(agent_generator_photo.router)