from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


class ManagerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """restricts access to staff members or users un the Managers group"""

    def test_func(self):
        user = self.request.user
        return (
                user.is_staff
                or user.groups.filter(name__in=['Managers', 'HR']).exists()
        )


class OwnerOrStaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """allows editing/deleting only by the object's owner (user field) or staff"""

    def test_func(self):
        obj = self.get_object()
        return self.request.user.is_staff or obj.user == self.request.user


class HRRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """Restrict access to staff or users in the HR group"""

    def test_func(self):
        user = self.request.user
        return user.is_staff or user.groups.filter(name='HR').exists()