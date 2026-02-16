from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from user_app.models import Userreg, Booking, Review
from admin_app.models import Profiles, CommunityGallery
from photographers.models import Photographerreg, GalleryImage
from .models import RatingReview


def homepage(request):
    """Show homepage.html for unauthenticated users"""
    if request.session.get('user_type') == 'user':
        return redirect('user_view')
    
    photographers = Photographerreg.objects.all()[:4]
    
    try:
        community_gallery_items = CommunityGallery.objects.filter(is_active=True)
        community_gallery = []
        for item in community_gallery_items:
            community_gallery.append({
                'image': item.image.url,
                'title': item.title,
                'description': item.description,
                'category': item.category,
                'layout_class': item.layout_class,
                'photographerName': item.photographer_name
            })
    except Exception as e:
        community_gallery = [
            {
                'image': 'https://images.unsplash.com/photo-1542038784456-1ea8e935640e',
                'title': 'Golden Hour Portrait',
                'description': 'Beautiful portrait taken during golden hour',
                'category': 'portrait',
                'layout_class': 'portrait',
                'photographerName': 'John Doe'
            },
        ]
    
    data = {
        'photographers': photographers,
        'community_gallery': community_gallery
    }
    return render(request, 'homepage.html', data)

def user_view(request):
    """Show user_index.html for logged-in users"""
    if 'user_type' not in request.session or request.session['user_type'] != 'user':
        return redirect('homepage')
    
    # Get photographers and prepare data for template
    photographers_list = []
    photographers = Photographerreg.objects.all()[:4]
    
    for photographer in photographers:
        photographers_list.append({
            'id': photographer.id,  # Make sure this is included
            'fullname': photographer.fullname,
            'brandname': photographer.brandname,
            'name': photographer.brandname or photographer.fullname,
            'skills': photographer.skills,
            'experience_years': photographer.experience_years,
            'experience': photographer.experience_years,
            'location': photographer.location,
            'camera': photographer.camera,
            'device_name': photographer.camera,
            'photographerimage': photographer.photographerimage,
            'is_verified': photographer.is_verified if hasattr(photographer, 'is_verified') else False,
            'rating': getattr(photographer, 'rating', 4.5),
        })
    
    try:
        community_gallery_items = CommunityGallery.objects.filter(is_active=True)
        community_gallery = []
        for item in community_gallery_items:
            community_gallery.append({
                'image': item.image.url,
                'title': item.title,
                'description': item.description,
                'category': item.category,
                'layout_class': item.layout_class,
                'photographerName': item.photographer_name
            })
    except Exception as e:
        community_gallery = [
            {
                'image': 'https://images.unsplash.com/photo-1542038784456-1ea8e935640e',
                'title': 'Golden Hour Portrait',
                'description': 'Beautiful portrait taken during golden hour',
                'category': 'portrait',
                'layout_class': 'portrait',
                'photographerName': 'John Doe'
            },
        ]
    
    data = {
        'photographers': photographers_list,  # Use the prepared list
        'community_gallery': community_gallery
    }
    return render(request, 'user_index.html', data)

def user_reg(request):
    return render(request, 'user_reg.html')

def save_userreg(request):
    if request.method == "POST":
        name = request.POST.get('name')
        email = request.POST.get('email')
        address = request.POST.get('address')
        phone = request.POST.get('phone')
        userimage = request.FILES.get('userimage')
        password = request.POST.get('password')
        confirmPassword = request.POST.get('confirmPassword')
        
        # Check if passwords match
        if password != confirmPassword:
            messages.error(request, "Passwords do not match!")
            return redirect('user_reg')
            
        # Check if email already exists
        if Userreg.objects.filter(email=email).exists():
            messages.error(request, "Email already registered!")
            return redirect('user_reg')
            
        data = Userreg(
            name=name, 
            email=email, 
            address=address, 
            phone=phone, 
            userimage=userimage, 
            password=password, 
            confirmPassword=confirmPassword
        )
        data.save()
        
        # CRITICAL: Create Django User for follow system
        ensure_django_user_exists(email, name)
        
        messages.success(request, "Registration successful! You can now login.")
    return redirect('user_login')

def update_user(request, id):
    user = get_object_or_404(Userreg, id=id)

    if request.method == "POST":
        user.name = request.POST.get('name')
        user.email = request.POST.get('email')
        user.address = request.POST.get('address')
        user.phone = request.POST.get('phone')

        # Handle profile image
        if 'userimage' in request.FILES and request.FILES['userimage']:
            user.userimage = request.FILES['userimage']

        # Handle password update only if provided
        new_password = request.POST.get('password')
        if new_password and new_password.strip() != "":
            user.password = new_password  # You can hash it if needed

        user.save()
        messages.success(request, "Profile updated successfully!")
        return redirect('user_view')  # Redirect back to dashboard or profile view

    # For GET request – show the form prefilled
    return render(request, 'user_update.html', {'user': user})


from django.contrib.auth.models import User

def ensure_django_user_exists(email, name=None):
    """Ensure a Django User exists for the given email and return the User object"""
    try:
        return User.objects.get(email=email)
    except User.DoesNotExist:
        # Create Django User
        username = email.split('@')[0]
        counter = 1
        original_username = username
        while User.objects.filter(username=username).exists():
            username = f"{original_username}{counter}"
            counter += 1
        
        first_name = name.split()[0] if name else ''
        
        user = User.objects.create(
            username=username,
            email=email,
            first_name=first_name,
            is_active=True
        )
        print(f"✓ Created Django User for: {email}")
        return user

def user_login(request):
    return render(request, 'user_login.html')

def check_login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Admin login (single account)
        if email == 'admin@gmail.com' and password == 'admin#123':
            request.session['user_type'] = 'admin'
            request.session['username'] = 'Admin'
            messages.success(request, "Welcome back, Admin!")
            return redirect('adminindex')

        # Photographer login
        try:
            photographer = Photographerreg.objects.get(email=email, password=password)
            request.session['user_type'] = 'photographer'
            request.session['userid'] = photographer.id
            request.session['useremail'] = email
            request.session['userpassword'] = password
            request.session['username'] = photographer.fullname
            request.session['userbrand'] = photographer.brandname
            request.session['userphone'] = photographer.phone
            request.session['userbio'] = photographer.bio
            request.session['userportfoliolink'] = photographer.portfoliolink
            
            # Ensure photographer has Django User for follow system
            ensure_django_user_exists(email, photographer.fullname)
            
            messages.success(request, f"Welcome back, {photographer.fullname}!")
            return redirect('view_dash')
        except Photographerreg.DoesNotExist:
            pass

        # Normal user login - UPDATED
        try:
            user = Userreg.objects.get(email=email, password=password)
            request.session['user_type'] = 'user'
            request.session['userid'] = user.id
            request.session['username'] = user.name
            request.session['userphone'] = user.phone
            request.session['useraddress'] = user.address
            request.session['useremail'] = user.email
            
            # CRITICAL: Ensure Django User exists for follow system
            ensure_django_user_exists(email, user.name)
            
            messages.success(request, f"Welcome back, {user.name}!")
            return redirect('user_view')
        except Userreg.DoesNotExist:
            pass

        # Invalid login
        messages.error(request, 'Invalid email or password')
        return render(request, 'user_login.html')

    return render(request, 'user_login.html') 

from django.core.mail import send_mail
from django.contrib import messages
from django.shortcuts import render, redirect
from django.conf import settings
import random
from .models import Userreg

def forgot_password(request):
    return render(request, 'forgotpassword.html')

def send_otp(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = Userreg.objects.get(email=email)
        except Userreg.DoesNotExist:
            messages.error(request, "Not a registered email.")
            return redirect('forgot_password')

        otp = random.randint(100000, 999999)
        request.session['reset_email'] = email
        request.session['otp'] = str(otp)

        # Send OTP via email
        send_mail(
            'Your HireLens Password Reset OTP',
            f'Your OTP for password reset is: {otp}',
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )

        messages.success(request, f"✅ OTP sent to {email}. Please check your inbox.")
        return render(request, 'forgotpassword.html', {'step': 'otp', 'email': email})

    return redirect('forgot_password')


def verify_otp(request):
    if request.method == 'POST':
        entered_otp = request.POST.get('otp')
        session_otp = request.session.get('otp')
        email = request.POST.get('email')

        if entered_otp == session_otp:
            messages.success(request, "✅ OTP verified successfully!")
            return render(request, 'forgotpassword.html', {'step': 'reset', 'email': email})
        else:
            messages.error(request, "❌ Invalid OTP. Please try again.")
            return render(request, 'forgotpassword.html', {'step': 'otp', 'email': email})

    return redirect('forgot_password')


def reset_password(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if password != confirm_password:
            messages.error(request, "❌ Passwords do not match.")
            return render(request, 'forgotpassword.html', {'step': 'reset', 'email': email})

        try:
            user = Userreg.objects.get(email=email)
            user.password = password
            user.confirmPassword = confirm_password
            user.save()
            messages.success(request, "✅ Password updated successfully! You can now log in.")
            request.session.flush()
            return redirect('user_login')
        except Userreg.DoesNotExist:
            messages.error(request, "❌ Something went wrong. Please try again.")

    return redirect('forgot_password')



def user_logout(request):
    user_type = request.session.get('user_type')
    request.session.flush()
    return redirect('homepage')  # Redirect to homepage after logout

def findphotographers(request):
    photographers = Photographerreg.objects.all()
    return render(request, 'find_photographers.html', {'photographers': photographers})

def user_gallery(request):
    gallery_images = GalleryImage.objects.filter(is_active=True).select_related('photographer').order_by('-uploaded_at')
    
    total_images = gallery_images.count()
    total_photographers = Photographerreg.objects.count()
    premium_count = gallery_images.filter(is_premium=True).count()
    
    return render(request, 'user_gallery.html', {
        'gallery_images': gallery_images,
        'total_images': total_images,
        'total_photographers': total_photographers,
        'premium_count': premium_count
    })

def view_booking(request):
    photographers = Photographerreg.objects.all()
    return render(request, 'booking_form.html', {'photographers': photographers})


def save_booking(request):
    if request.method == 'POST':
        try:
            full_name = request.POST.get('fullName')
            email = request.POST.get('email')
            phone = request.POST.get('phone')
            event_type = request.POST.get('eventType')
            date = request.POST.get('date')
            time = request.POST.get('time') or None
            location = request.POST.get('location')
            hours = request.POST.get('hours') or None
            budget = request.POST.get('budget') or None
            message = request.POST.get('message')
            package = request.POST.get('package', 'Basic')
            preferences = request.POST.get('preferences')
            photographer_id = request.POST.get('photographer')
            
            print(f"Booking data received: {full_name}, {email}, Photographer ID: {photographer_id}")
            
            if not photographer_id:
                messages.error(request, "❌ Please select a photographer.")
                return redirect('view_booking')
            
            # Get photographer
            photographer = Photographerreg.objects.get(id=photographer_id)
            
            # Get user if logged in
            user = None
            if 'user_type' in request.session and request.session['user_type'] == 'user':
                try:
                    user = Userreg.objects.get(id=request.session.get('userid'))
                except Userreg.DoesNotExist:
                    pass
            
            # Create booking using user_app's Booking model
            booking = Booking(
                user=user,  # This can be None for guest bookings
                photographer=photographer,
                full_name=full_name,
                email=email,
                phone=phone,
                event_type=event_type,
                date=date,
                time=time,
                location=location,
                hours=hours,
                budget=budget,
                message=message,
                package=package.capitalize(),
                preferences=preferences
            )
            booking.save()
            
            print(f"Booking saved successfully with ID: {booking.id}")
            messages.success(request, "✅ Your booking request has been sent successfully!")
            
        except Photographerreg.DoesNotExist:
            messages.error(request, "❌ Selected photographer not found.")
        except Exception as e:
            messages.error(request, f"❌ Error creating booking: {str(e)}")
            print(f"Booking error: {str(e)}")
            
    return redirect('my_bookings')

def my_bookings(request):
    """Display all bookings made by the logged-in user"""
    if 'user_type' not in request.session or request.session['user_type'] != 'user':
        messages.error(request, "Please log in as a user to view bookings.")
        return redirect('user_login')

    user_email = request.session.get('useremail')
    
    # Get bookings for the logged-in user by email, ordered by most recent first
    bookings = Booking.objects.filter(email=user_email).order_by('-created_at')
    
    # Count different status types for statistics
    total_bookings = bookings.count()
    pending_bookings = bookings.filter(status='pending').count()
    confirmed_bookings = bookings.filter(status='confirmed').count()
    completed_bookings = bookings.filter(status='completed').count()
    cancelled_bookings = bookings.filter(status='cancelled').count()

    context = {
        'bookings': bookings,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'confirmed_bookings': confirmed_bookings,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
    }
    
    return render(request, 'my_bookings.html', context)

def cancel_booking(request, booking_id):
    """Handle booking cancellation"""
    if 'user_type' not in request.session or request.session['user_type'] != 'user':
        messages.error(request, "Please log in as a user to cancel bookings.")
        return redirect('user_login')
    
    if request.method == 'POST':
        # Get the booking object
        booking = get_object_or_404(Booking, id=booking_id, email=request.session.get('useremail'))
        
        # Check if booking can be cancelled (only pending or confirmed bookings)
        if booking.status in ['pending', 'confirmed']:
            # Update booking status to cancelled
            booking.status = 'cancelled'
            booking.save()
            
            messages.success(request, f"Booking #{booking_id} has been cancelled successfully.")
        else:
            messages.error(request, "This booking cannot be cancelled.")
    
    return redirect('my_bookings')


# #overall review for the community
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.models import User
from user_app.models import Review  # community reviews

def submit_review(request):
    if request.method == "POST":
        # Check if user is logged in via session
        user_id = request.session.get('userid')
        if not user_id or request.session.get('user_type') != 'user':
            messages.error(request, "Please login to submit a review!")
            return redirect('user_login')  # redirect to login page
        
        review_content = request.POST.get('review-text', '').strip()
        
        # Validate input
        if not review_content:
            messages.error(request, "Please write a review before submitting!")
            return redirect('user_view')
        
        try:
            user = get_object_or_404(User, id=user_id)
            
            # Save the community review
            Review.objects.create(
                user=user,
                content=review_content
            )
            
            messages.success(request, "Your review has been submitted successfully!")
        
        except Exception as e:
            messages.error(request, f"Failed to submit review: {str(e)}")
    
    return redirect('user_view')


#review for photographers
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import RatingReview
from photographers.models import Photographerreg  # adjust to your app structure


# ✅ Display review page and all reviews for a photographer
def review_page(request, photographer_id):
    photographer = get_object_or_404(Photographerreg, id=photographer_id)
    reviews = RatingReview.objects.filter(photographer=photographer)
    user_name = request.session.get('username')  # show name if logged in
    return render(request, 'ratings_reviews.html', {
        'reviews': reviews,
        'photographer': photographer,
        'user_name': user_name
    })


# ✅ Save a new review
def save_review(request, photographer_id):
    if 'userid' not in request.session:
        messages.error(request, "Please log in to submit a review.")
        return redirect('user_login')

    photographer = get_object_or_404(Photographerreg, id=photographer_id)
    user_name = request.session.get('username')

    if request.method == "POST":
        rating = request.POST.get('rating')
        review_text = request.POST.get('review')

        # validation
        if not rating or not review_text:
            messages.error(request, "Please fill in all fields.")
            return redirect('review_page', photographer_id=photographer_id)

        # save to database
        RatingReview.objects.create(
            photographer=photographer,
            name=user_name,
            ratings=rating,
            reviews=review_text,
        )

        messages.success(request, "Thank you for your review!")

        # ✅ Redirect clears old form data
        return redirect('review_page', photographer_id=photographer_id)

    return redirect('review_page', photographer_id=photographer_id)


from user_app.models import PhotographerProfile, Follow, Post

def single_details(request, id):
    photographer = get_object_or_404(Photographerreg, id=id)
    reviews = photographer.reviews.all()
    user_name = request.session.get('username', 'Guest')
    
    # Get or create PhotographerProfile with Django User
    photographer_user = ensure_django_user_exists(photographer.email, photographer.fullname)
    
    photographer_profile, created = PhotographerProfile.objects.get_or_create(
        user=photographer_user,
        defaults={
            'photographer': photographer,
            'profile_image': photographer.photographerimage,
            'bio': photographer.bio,
            'location': f"{photographer.city}, {photographer.location}" if photographer.city and photographer.location else photographer.location or photographer.city or ""
        }
    )
    
    # Check if current user is following this photographer
    is_following = False
    user_email = request.session.get('useremail')
    if user_email:
        try:
            logged_in_user = User.objects.get(email=user_email)
            is_following = Follow.objects.filter(
                follower=logged_in_user,
                following_photographer=photographer_profile
            ).exists()
        except User.DoesNotExist:
            # Create Django User for the logged-in user if it doesn't exist
            user_name = request.session.get('username', '')
            logged_in_user = ensure_django_user_exists(user_email, user_name)
            is_following = False

    # Get follow counts and posts count
    followers_count = Follow.objects.filter(following_photographer=photographer_profile).count()
    following_count = Follow.objects.filter(follower=photographer_user).count()
    posts_count = Post.objects.filter(photographer=photographer_profile).count()

    return render(request, 'single_details.html', {
        'photographer': photographer,
        'photographer_profile': photographer_profile,
        'reviews': reviews,
        'user_name': user_name,
        'is_following': is_following,
        'followers_count': followers_count,
        'following_count': following_count,
        'posts_count': posts_count,
    })


def user_profile(request):
    # Check if user is logged in
    user_email = request.session.get('useremail')
    if not user_email:
        messages.error(request, "Please log in to view your profile.")
        return redirect('user_login')

    try:
        user = Userreg.objects.get(email=user_email)
    except Userreg.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('user_login')

    # Corrected Booking queries
    recent_bookings = Booking.objects.filter(user=user).order_by('-id')[:5]
    total_bookings = Booking.objects.filter(user=user).count()
    completed_bookings = Booking.objects.filter(user=user, status='completed').count()

    context = {
        'user': user,
        'recent_bookings': recent_bookings,
        'total_bookings': total_bookings,
        'completed_bookings': completed_bookings,
    }
    return render(request, 'user_profile.html', context)

from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from .models import PhotographerProfile, Follow, Post, Like, Comment
from photographers.models import Photographerreg
from django.contrib.auth.models import User

def photographer_profile(request, username):
    """Enhanced photographer profile page"""
    photographer_user = get_object_or_404(User, username=username)
    photographer_profile = get_object_or_404(PhotographerProfile, user=photographer_user)
    
    # Get photographer details from Photographerreg model
    try:
        photographer_details = Photographerreg.objects.get(email=photographer_user.email)
    except Photographerreg.DoesNotExist:
        photographer_details = None
    
    posts = Post.objects.filter(photographer=photographer_profile).order_by('-created_at')
    
    # Check if current user is following this photographer
    is_following = False
    if request.user.is_authenticated:
        is_following = Follow.objects.filter(
            follower=request.user, 
            following_photographer=photographer_profile
        ).exists()
    
    followers_count = Follow.objects.filter(following_photographer=photographer_profile).count()
    following_count = Follow.objects.filter(follower=photographer_user).count()
    
    context = {
        'photographer_profile': photographer_profile,
        'photographer_details': photographer_details,
        'posts': posts,
        'is_following': is_following,
        'followers_count': followers_count,
        'following_count': following_count,
    }
    
    return render(request, 'Following.html', context)

from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth.models import User
from .models import PhotographerProfile, Follow
from .models import PhotographerProfile, Follow, Post, Like


def toggle_follow(request, photographer_id):
    """Toggle follow/unfollow a photographer"""
    # Check if user is logged in using session
    user_email = request.session.get('useremail')
    if not user_email:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'error': 'Authentication required'}, status=401)
        else:
            messages.error(request, "Please log in to follow photographers.")
            return redirect('user_login')
    
    try:
        # Get the logged-in user from User model
        logged_in_user = User.objects.get(email=user_email)
    except User.DoesNotExist:
        # Create Django User if it doesn't exist
        user_name = request.session.get('username', '')
        logged_in_user = ensure_django_user_exists(user_email, user_name)
    
    photographer_profile = get_object_or_404(PhotographerProfile, id=photographer_id)
    
    # Check if already following
    try:
        follow = Follow.objects.get(
            follower=logged_in_user,
            following_photographer=photographer_profile
        )
        # Already following, so unfollow
        follow.delete()
        is_following = False
        action_message = f"You have unfollowed {photographer_profile.user.username}"
    except Follow.DoesNotExist:
        # Not following, so create follow
        Follow.objects.create(
            follower=logged_in_user,
            following_photographer=photographer_profile
        )
        is_following = True
        action_message = f"You are now following {photographer_profile.user.username}"
    
    # Get updated followers count
    followers_count = Follow.objects.filter(following_photographer=photographer_profile).count()
    
    # Handle AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'is_following': is_following,
            'followers_count': followers_count,
            'action_message': action_message
        })
    
    # For regular HTTP requests, show message and redirect back
    messages.success(request, action_message)
    return redirect('single_details', id=photographer_profile.photographer.id)
def toggle_like(request, post_id):
    """Toggle like/unlike a post"""
    print(f"DEBUG: toggle_like called for post {post_id}")
    
    # Check if user is logged in using session
    user_email = request.session.get('useremail')
    print(f"DEBUG: User email from session: {user_email}")
    
    if not user_email:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'error': 'Authentication required'}, status=401)
        else:
            messages.error(request, "Please log in to like posts.")
            return redirect('user_login')
    
    try:
        # Get the logged-in user from User model
        user = User.objects.get(email=user_email)
        print(f"DEBUG: Found user: {user.username} ({user.email})")
    except User.DoesNotExist:
        # Create Django User if it doesn't exist
        user_name = request.session.get('username', '')
        user = ensure_django_user_exists(user_email, user_name)
        print(f"DEBUG: Created new user: {user.username} ({user.email})")
    
    post = get_object_or_404(Post, id=post_id)
    print(f"DEBUG: Found post: {post.id} by {post.photographer.user.username}")
    
    # Check if user already liked the post
    try:
        like = Like.objects.get(user=user, post=post)
        like.delete()
        liked = False
        print(f"DEBUG: Like removed")
    except Like.DoesNotExist:
        Like.objects.create(user=user, post=post)
        liked = True
        print(f"DEBUG: Like created")
    
    total_likes = post.likes.count()
    print(f"DEBUG: Total likes: {total_likes}")
    
     # Handle AJAX requests
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'liked': liked,
            'total_likes': total_likes
        })
    
    # For regular HTTP requests, redirect back
    return redirect('user_feed')


def add_comment(request, post_id):
    """Add comment to a post"""
    # Check if user is logged in using session
    user_email = request.session.get('useremail')
    if not user_email:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'error': 'Authentication required'}, status=401)
        else:
            messages.error(request, "Please log in to comment on posts.")
            return redirect('user_login')
    
    try:
        # Get the logged-in user from User model
        user = User.objects.get(email=user_email)
    except User.DoesNotExist:
        # Create Django User if it doesn't exist
        user_name = request.session.get('username', '')
        user = ensure_django_user_exists(user_email, user_name)
    
    post = get_object_or_404(Post, id=post_id)
    text = request.POST.get('text', '').strip()
    
    if text:
        comment = Comment.objects.create(user=user, post=post, text=text)
        
        # Handle AJAX requests
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'comment_id': comment.id,
                'username': user.username,
                'text': comment.text,
                'created_at': comment.created_at.isoformat()
            })
        else:
            messages.success(request, "Comment added successfully!")
    else:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'error': 'Comment text is required'}, status=400)
        else:
            messages.error(request, "Comment text is required")
    
    # Always redirect back to user feed after adding comment
    return redirect('user_feed')

def delete_comment(request, comment_id):
    """Delete a comment"""
    user_email = request.session.get('useremail')
    if not user_email:
        messages.error(request, "Please log in to delete comments.")
        return redirect('user_login')
    
    try:
        user = User.objects.get(email=user_email)
    except User.DoesNotExist:
        user_name = request.session.get('username', '')
        user = ensure_django_user_exists(user_email, user_name)
    
    comment = get_object_or_404(Comment, id=comment_id)
    
    # Check if user owns the comment or is the post owner
    if comment.user == user or comment.post.photographer.user == user:
        comment.delete()
        messages.success(request, "Comment deleted successfully!")
    else:
        messages.error(request, "You are not authorized to delete this comment.")
    
    return redirect('user_feed')


def user_feed(request):
    """User feed showing posts from followed photographers"""
    user_email = request.session.get('useremail')
    if not user_email:
        messages.error(request, "Please log in to view your feed.")
        return redirect('user_login')
    
    # Get or create the Django User
    user_name = request.session.get('username', '')
    user = ensure_django_user_exists(user_email, user_name)
    
    # Get followed photographers
    followed_photographers = Follow.objects.filter(
        follower=user
    ).values_list('following_photographer', flat=True)
    
    # Get posts from followed photographers
    if followed_photographers:
        posts = Post.objects.filter(
            photographer__in=followed_photographers
        ).select_related(
            'photographer',
            'photographer__user',
            'photographer__photographer'
        ).prefetch_related(
            'likes',
            'comments',
            'comments__user'
        ).order_by('-created_at')
    else:
        posts = Post.objects.none()  # Empty if not following anyone
    
    # Pagination
    paginator = Paginator(posts, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get suggested photographers (not followed)
    suggested_photographers = PhotographerProfile.objects.exclude(
        id__in=followed_photographers
    )[:5]
    
    context = {
        'page_obj': page_obj,
        'suggested_photographers': suggested_photographers,
        'user': user,  # Pass the user object to template
        'logged_in_user': user  # For backward compatibility
    }
    
    return render(request, 'user_feed.html', context)

def create_post(request):
    """Create a new post (for photographers)"""
    if not request.user.is_authenticated:
        messages.error(request, "Please log in to create a post.")
        return redirect('user_login')
    
    try:
        photographer_profile = PhotographerProfile.objects.get(user=request.user)
    except PhotographerProfile.DoesNotExist:
        messages.error(request, "Only photographers can create posts.")
        return redirect('user_view')
    
    if request.method == 'POST':
        image = request.FILES.get('image')
        caption = request.POST.get('caption', '')
        location = request.POST.get('location', '')
        
        if image:
            post = Post.objects.create(
                photographer=photographer_profile,
                image=image,
                caption=caption,
                location=location
            )
            messages.success(request, "Post created successfully!")
            return redirect('photographer_profile', username=request.user.username)
        else:
            messages.error(request, "Please select an image.")
    
    return render(request, 'create_post.html')

def followed_photographers(request):
    """List of photographers the user follows"""
    user_email = request.session.get('useremail')
    if not user_email:
        messages.error(request, "Please log in to view followed photographers.")
        return redirect('user_login')
    
    try:
        user = User.objects.get(email=user_email)
    except User.DoesNotExist:
        user_name = request.session.get('username', '')
        user = ensure_django_user_exists(user_email, user_name)
    
    # Get followed photographers with their profiles
    followed = Follow.objects.filter(follower=user).select_related(
        'following_photographer',
        'following_photographer__user',
        'following_photographer__photographer'
    )
    
    context = {
        'followed_photographers': followed
    }
    
    return render(request, 'followed_photographers.html', context)