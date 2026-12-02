from django.db import migrations, models
import django.db.models.deletion
class Migration(migrations.Migration):
    dependencies = [('accounts', '0001_initial')]
    operations = [migrations.CreateModel(name='Address', fields=[
        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
        ('label', models.CharField(default='Home', max_length=40)),
        ('line1', models.CharField(max_length=200)), ('line2', models.CharField(blank=True, max_length=200)),
        ('city', models.CharField(max_length=100)), ('state', models.CharField(max_length=100)),
        ('postal_code', models.CharField(max_length=20)), ('country', models.CharField(default='India', max_length=100)),
        ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='addresses', to='accounts.user')),
    ])]
