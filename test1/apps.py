from django.apps import AppConfig

class Test1Config(AppConfig):
    name = 'test1'

    def user_logged_in(self, *args, **kwargs):
        from plans.models import Plan, UserPlan

        user = kwargs['user']
        default_plan = Plan.get_default_plan()
        if default_plan is not None:
            if not UserPlan.objects.filter(user=user, active=True).exists():
                UserPlan.objects.create(user=user, plan=default_plan, active=False, expire=None)

    def ready(self):
        from django.contrib.auth.signals import user_logged_in

        user_logged_in.connect(self.user_logged_in)
        return super().ready()
