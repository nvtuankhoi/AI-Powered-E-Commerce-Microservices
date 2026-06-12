import logging

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Interaction, UserBehaviorSummary

logger = logging.getLogger(__name__)

ACTION_FIELD_MAP = {
    'view': 'view_count',
    'click': 'click_count',
    'add_to_cart': 'cart_count',
    'purchase': 'purchase_count',
}


@receiver(post_save, sender=Interaction)
def update_behavior_summary(sender, instance, created, **kwargs):
    if not created or not instance.product_id:
        return

    field = ACTION_FIELD_MAP.get(instance.action)
    if not field:
        return

    try:
        summary, _ = UserBehaviorSummary.objects.get_or_create(
            user_id=instance.user_id,
            product_id=instance.product_id,
        )
        setattr(summary, field, getattr(summary, field) + 1)
        summary.recalculate_weight()
        logger.info(
            'Updated behavior summary for user=%s product=%s',
            instance.user_id,
            instance.product_id,
        )
    except Exception as exc:
        logger.error('Failed to update behavior summary: %s', exc)
