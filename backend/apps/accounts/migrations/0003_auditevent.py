from django.db import migrations, models
import django.db.models.deletion
class Migration(migrations.Migration):
    dependencies = [('accounts','0002_address')]
    operations = [migrations.CreateModel(name='AuditEvent', fields=[
        ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
        ('action',models.CharField(max_length=40)), ('detail',models.JSONField(default=dict)),
        ('created_at',models.DateTimeField(auto_now_add=True)),
        ('actor',models.ForeignKey(null=True,on_delete=django.db.models.deletion.SET_NULL,related_name='audit_actions',to='accounts.user')),
        ('target',models.ForeignKey(null=True,on_delete=django.db.models.deletion.SET_NULL,related_name='audit_targets',to='accounts.user')),
    ], options={'ordering':['-id']})]
