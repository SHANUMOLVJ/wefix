from django.db import models
from django.utils import timezone
from django.contrib.auth.hashers import make_password,check_password

class User(models.Model):
    username = models.CharField(max_length=255, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)

    def set_password(self, raw_password):
        """Hash the password before saving it to the database."""
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        """Check if the provided password matches the hashed password."""
        from django.contrib.auth.hashers import check_password
        return check_password(raw_password, self.password)

    def __str__(self):
        return self.username

class Worker(models.Model):
 
    user = models.OneToOneField(User, on_delete=models.CASCADE)  # Recommended approach
    username = models.CharField(max_length=255, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    work_assigned = models.BooleanField(default=False)  

    def __str__(self):
        return self.username
    
    def set_password(self, raw_password):
        """Hash the password before saving it to the database."""
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        """Check if the provided password matches the hashed password."""
        return check_password(raw_password, self.password)


    
class Contractor(models.Model):
    username = models.CharField(max_length=255, unique=True)# This creates a one-to-one relationship between User and Contractor
    company_name = models.CharField(max_length=255, unique=True)
    phone = models.CharField(max_length=15, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    last_login = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.company_name

    def set_password(self, raw_password):
        """Hash the password before saving it to the database."""
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        """Check if the provided password matches the hashed password."""
        return check_password(raw_password, self.password)
    
class WorkRequest(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    contractor = models.ForeignKey(Contractor, on_delete=models.CASCADE)
    work_description = models.TextField()
    date_requested = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=[('pending', 'Pending'), ('in_progress', 'In Progress'), ('completed', 'Completed')], default='pending')

    def __str__(self):
        return f'Work request from {self.user.username} to {self.contractor.company_name}'    
