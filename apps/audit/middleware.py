class AuditRequestMiddleware:
    def __init__(self, get_response): self.get_response = get_response
    def __call__(self, request):
        request.audit_ip = request.META.get('HTTP_X_FORWARDED_FOR', request.META.get('REMOTE_ADDR','')).split(',')[0]
        request.audit_user_agent = request.META.get('HTTP_USER_AGENT','')[:1000]
        return self.get_response(request)
