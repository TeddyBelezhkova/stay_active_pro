def role_flags(request):
    user = getattr(request, 'user', None)
    if user and user.is_authenticated:
        is_hr = user.is_staff or user.groups.filter(name='HR').exists()
        return {'is_hr': is_hr}
    return {'is_hr': False}