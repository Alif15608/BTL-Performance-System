import time
from django.contrib.auth import logout

class InactivityLogoutMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    def __call__(self, request):
        if request.user.is_authenticated:
            last_activity = request.session.get('last_activity', time.time())
            current_time = time.time()
            if current_time - last_activity > 600:
                logout(request)
            else:
                request.session['last_activity'] = current_time
        response = self.get_response(request)
        return response
