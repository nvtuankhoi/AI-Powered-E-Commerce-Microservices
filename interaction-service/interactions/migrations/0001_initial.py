from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Interaction',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('user_id', models.IntegerField(db_index=True)),
                ('product_id', models.IntegerField(blank=True, db_index=True, null=True)),
                ('session_id', models.CharField(db_index=True, max_length=100)),
                ('action', models.CharField(choices=[('view', 'View'), ('search', 'Search'), ('click', 'Click'), ('add_to_cart', 'Add to Cart'), ('remove_from_cart', 'Remove from Cart'), ('purchase', 'Purchase'), ('wishlist', 'Wishlist'), ('review', 'Review')], max_length=30)),
                ('query', models.CharField(blank=True, max_length=500)),
                ('metadata', models.JSONField(default=dict)),
                ('timestamp', models.DateTimeField(auto_now_add=True, db_index=True)),
            ],
            options={
                'indexes': [
                    models.Index(fields=['user_id', 'timestamp'], name='interaction_user_time_idx'),
                    models.Index(fields=['product_id', 'action'], name='interaction_prod_act_idx'),
                ],
            },
        ),
        migrations.CreateModel(
            name='UserBehaviorSummary',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('user_id', models.IntegerField()),
                ('product_id', models.IntegerField()),
                ('view_count', models.IntegerField(default=0)),
                ('click_count', models.IntegerField(default=0)),
                ('cart_count', models.IntegerField(default=0)),
                ('purchase_count', models.IntegerField(default=0)),
                ('weight', models.FloatField(default=0.0)),
            ],
            options={
                'unique_together': {('user_id', 'product_id')},
            },
        ),
    ]
