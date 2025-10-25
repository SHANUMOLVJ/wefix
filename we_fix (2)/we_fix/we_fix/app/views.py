from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.validators import EmailValidator
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from .models import *

#USER



def home(request):
    return render(request, 'user/home.html')


def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        try:
            EmailValidator()(email)
        except ValidationError:
            messages.error(request, "Please enter a valid email address.")
            return redirect('register')

        # Check if passwords match
        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        # Validate password strength
        try:
            validate_password(password1)
        except ValidationError as e:
            for error in e.messages:
                messages.error(request, error)
            return redirect('register')

        # Check if the username is already taken
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('register')

        # Create new user
        user = User(username=username, email=email)
        user.set_password(password1)  # Hash the password
        user.save()

        messages.success(request, 'Registration successful! You can now log in.')
        return redirect('login')  # Redirect to the login page after successful registration

    return render(request, 'user/register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        
        # Try to get the user from the database
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            messages.error(request, "Invalid username or password.")
            return redirect('login')
        
        # Check if the password matches
        if user.check_password(password):
            # Store user ID in session to track login
            request.session['user_id'] = user.id
            request.session['username'] = user.username
            
            messages.success(request, "Login successful!")
            return redirect('user_dashboard')  # Redirect to user dashboard
        else:
            messages.error(request, "Invalid username or password.")
            return redirect('login')  # Redirect back to the login page
    
    return render(request, 'user/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully')
    return redirect('login')



def user_dashboard(request):
    contractors = Contractor.objects.all()  # Fetch all contractors

    if request.method == 'POST':
        contractor_id = request.POST.get('contractor')
        work_description = request.POST.get('work_description')

        if contractor_id and work_description:
            try:
                contractor = Contractor.objects.get(id=contractor_id)
                work_request = WorkRequest(user=request.user, contractor=contractor, work_description=work_description)
                work_request.save()
                messages.success(request, 'Your work request has been submitted successfully.')
                return redirect('user_dashboard')  # Redirect to refresh the page after submission
            except Contractor.DoesNotExist:
                messages.error(request, 'Selected contractor does not exist.')
        else:
            messages.error(request, 'Please provide a valid work description and select a contractor.')

    return render(request, 'user/user_dashboard.html', {'contractors': contractors})



#WORKER




def worker_register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        # Check if passwords match
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return redirect('worker_register')

        # Check if the username already exists in Worker table
        if Worker.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return redirect('worker_register')

        # Check if the email already exists in Worker table
        if Worker.objects.filter(email=email).exists():
            messages.error(request, 'Email already in use.')
            return redirect('worker_register')

        # Create a new Worker instance
        worker = Worker(username=username, email=email, password=password1)
        worker.set_password(password1)  # Hash the password before saving
        worker.save()

        messages.success(request, 'Registration successful! You can now log in.')
        return redirect('worker_login')  # Redirect to worker login page after successful registration

    return render(request, 'worker/worker_register.html')


def worker_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        
        # Try to get the user from the database
        try:
            worker = Worker.objects.get(username=username)
        except Worker.DoesNotExist:
            messages.error(request, "Invalid username or password.")
            return redirect('login')
        
        # Check if the password matches
        if worker.check_password(password):
            # Store user ID in session to track login
            request.session['user_id'] = worker.id
            request.session['username'] = worker.username
            
            messages.success(request, "Login successful!")
            return redirect('worker_dashboard')  # Redirect to user dashboard
        else:
            messages.error(request, "Invalid username or password.")
            return redirect('login')  # Redirect back to the login page
    
    return render(request, 'worker/worker_login.html')



from django.shortcuts import render, get_object_or_404
from .models import Worker

def worker_dashboard(request):
    worker = Worker.objects.all()  # Avoids 404 error

    if not worker:
        return render(request, 'worker/worker_dashboard.html', {'error': 'No worker found'})

    return render(request, 'worker/worker_dashboard.html', {'worker': worker})

def worker_logout(request):
    logout(request)
    return redirect('worker_login')  # Redirect to login page after logout




#ADMIN


@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('admin_login')  # Ensure only superusers can access the admin dashboard

    return render(request, 'admin/admin_dashboard.html')


def admin_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        # Custom login check for admin username and password
        if username == 'admin' and password == 'admin':
            # Check if user with the custom admin credentials exists
            user = User.objects.filter(username='admin').first()

            if user is not None:
                # Log the user in
                login(request, user)
                return redirect('admin_dashboard')  # Redirect to your custom admin dashboard
            else:
                messages.error(request, 'Admin user not found.')
                return redirect('admin_login')
        else:
            messages.error(request, 'Invalid username or password.')
            return redirect('admin_login')

    return render(request, 'admin/admin_login.html')

def admin_logout(request):
    logout(request)
    return redirect('admin_login')  # Redirect to login page after logout



def contractor_register(request):
    if request.method == 'POST':
        username = request.POST['username']
        company_name = request.POST['company_name']
        email = request.POST['email']
        phone = request.POST['phone']
        password1 = request.POST['password1']
        password2 = request.POST['password2']

        # Check if passwords match
        if password1 != password2:
            messages.error(request, 'Passwords do not match.')
            return redirect('contractor_register')

        # Check if the company name or email already exists
        if Contractor.objects.filter(company_name=company_name).exists():
            messages.error(request, 'Company name already taken.')
            return redirect('contractor_register')
        if Contractor.objects.filter(email=email).exists():
            messages.error(request, 'Email already in use.')
            return redirect('contractor_register')
        if Contractor.objects.filter(phone=phone).exists():
            messages.error(request, 'Phone number already in use.')
            return redirect('contractor_register')

        # Create new contractor
        contractor = Contractor.objects.create(
            username=username,
            company_name=company_name,
            email=email,
            phone=phone,
            password=password1
        )
        contractor.set_password(password1)
        contractor.save()

        messages.success(request, 'Registration successful! You can now log in.')
        return redirect('contractor_login')  # Redirect to contractor login page after successful registration

    return render(request, 'contractor/contractor_register.html')


def contractor_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        next_url = request.GET.get('next', 'contractor_dashboard')  # Default to contractor_dashboard if 'next' is not in GET

        try:
            contractor = Contractor.objects.get(username=username)

            if contractor.check_password(password):
                request.session['contractor_id'] = contractor.id
                return redirect(next_url)  # Redirect to the 'next' URL or default to dashboard

            else:
                messages.error(request, 'Invalid credentials.')

        except Contractor.DoesNotExist:
            messages.error(request, 'Invalid credentials.')

    return render(request, 'contractor/contractor_login.html')



def contractor_dashboard(request):
    if not request.user.is_authenticated:
        # Redirect to login page if the user is not authenticated
        return redirect('contractor_login')  # Replace 'login' with your actual login URL if needed

    try:
        contractor = Contractor.objects.get(user=request.user)  # Get the contractor associated with the logged-in user
    except Contractor.DoesNotExist:
        # Handle case where the contractor doesn't exist for this user
        messages.error(request, "You are not registered as a contractor.")
        return redirect('contractor_registration')  # Redirect to contractor registration page if needed
    
    # Fetch all pending work requests for this contractor
    work_requests = WorkRequest.objects.filter(contractor=contractor, status='pending')
    
    # Get the total number of workers associated with the contractor
    workers = contractor.worker_set.all()  # Adjust this according to your model relationships
    total_workers = workers.count()

    if request.method == 'POST':
        selected_workers = request.POST.getlist('workers')  # Get selected workers' IDs
        work_description = request.POST.get('work_description')  # Get work description
        
        if selected_workers and work_description:
            # Assign work to selected workers
            for worker_id in selected_workers:
                try:
                    worker = Worker.objects.get(id=worker_id)
                    if not worker.work_assigned:  # Ensure the worker is not already assigned
                        worker.work_assigned = True  # Assuming 'work_assigned' is a field in your Worker model
                        worker.save()
                    else:
                        messages.warning(request, f"Worker {worker.username} is already assigned to another task.")
                except Worker.DoesNotExist:
                    messages.error(request, f"Worker with ID {worker_id} does not exist.")
                    continue  # Skip to the next worker if one doesn't exist

            # Optionally, mark work request as 'assigned'
            for work_request in work_requests:
                work_request.status = 'in_progress'  # Or any other logic to mark work as in progress
                work_request.save()

            messages.success(request, f'Work has been assigned to {len(selected_workers)} workers.')
            return redirect('contractor_dashboard')  # Redirect to the dashboard after form submission
        else:
            messages.error(request, 'Please select workers and provide a work description.')

    return render(request, 'contractor/contractor_dashboard.html', {
        'workers': workers,
        'total_workers': total_workers,
        'work_requests': work_requests,
    })