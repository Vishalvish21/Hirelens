from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from photographers.models import Photographerreg, GalleryImage
from user_app.models import Booking 

# Create your views here.


from user_app.models import Post  # make sure this is imported
from django.utils import timezone

def view_dash(request):
    # Get basic session info
    username = request.session.get('username')
    userbrand = request.session.get('userbrand')
    useremail = request.session.get('useremail')

    # Get full photographer object
    photographer = None
    photographer_id = request.session.get('photographer_id') or request.session.get('userid')
    if photographer_id:
        photographer = Photographerreg.objects.filter(id=photographer_id).first()

    # Initialize photographer_profile
    photographer_profile = None

    # Get photographer's bookings
    bookings = []
    total_bookings = 0
    unread_bookings_count = 0
    upcoming_bookings = []

    try:
        if photographer:
            bookings = Booking.objects.filter(photographer=photographer)
            total_bookings = bookings.count()
            unread_bookings_count = bookings.filter(is_read=False).count()

            today = timezone.now().date()
            upcoming_bookings = bookings.filter(
                date__gte=today, status__in=['pending', 'confirmed']
            ).order_by('date')[:5]
    except Exception as e:
        print(f"Database error: {e}")

    # Gallery count (number of feed posts) and photographer profile
    post_count = 0
    try:
        if photographer:
            photographer_profile = PhotographerProfile.objects.filter(photographer=photographer).first()
            if photographer_profile:
                post_count = Post.objects.filter(photographer=photographer_profile).count()
    except Exception as e:
        print(f"Error fetching post count: {e}")

    # Total followers count - FIXED
    total_followers = 0
    try:
        if photographer_profile:
            total_followers = Follow.objects.filter(following_photographer=photographer_profile).count()
        elif photographer:
            # If no photographer profile exists, create one or handle gracefully
            print("No photographer profile found for followers count")
    except Exception as e:
        print(f"Error fetching followers count: {e}")

    # Recent works (last 4 posts by this photographer)
    recent_posts = []
    try:
        if photographer_profile:
            recent_posts = Post.objects.filter(photographer=photographer_profile).select_related(
                'photographer', 'photographer__user'
            ).prefetch_related('likes', 'comments')[:4]
    except Exception as e:
        print(f"Error fetching recent posts: {e}")

    # Average rating placeholder
    average_rating = 4.5

    context = {
        'username': username,
        'userbrand': userbrand,
        'useremail': useremail,
        'photographer': photographer,
        'photographer_profile': photographer_profile,  # Add this to context
        'total_bookings': total_bookings,
        'gallery_count': post_count,
        'unread_bookings_count': unread_bookings_count,
        'average_rating': average_rating,
        'total_followers': total_followers,
        'upcoming_bookings': upcoming_bookings,
        'recent_posts': recent_posts,
    }

    return render(request, 'index.html', context)



def photographerreg(request):
    return render(request, 'photographerreg.html')


def save_photographerreg(request):
    if request.method == "POST":
        try:
            # Personal Information
            fullname = request.POST.get('fullname')
            brandname = request.POST.get('brandname')
            email = request.POST.get('email')
            phone = request.POST.get('phone')
            password = request.POST.get('password')
            confirm_password = request.POST.get('confirmPassword')
            bio = request.POST.get('bio')
            portfoliolink = request.POST.get('portfoliolink')

            # Location Details
            location = request.POST.get('location')
            city = request.POST.get('city')
            address = request.POST.get('address')
            zipcode = request.POST.get('zipcode')
            service_areas = request.POST.get('service_areas')

            # Professional Experience
            experience_years = request.POST.get('experience_years')
            works_completed = request.POST.get('works_completed', 0)
            hourly_rate = request.POST.get('hourly_rate')
            availability = request.POST.get('availability')

            # Photography Profile
            role = request.POST.get('role')
            specialty = request.POST.get('specialty')
            experience = request.POST.get('experience')

            # Multi-select checkboxes
            camera = ",".join(request.POST.getlist('camera'))
            skills = ",".join(request.POST.getlist('skills'))

            membership = request.POST.get('membership', 'free')
            agreed_terms = request.POST.get('agreed_terms') == "on"
            subscribed_newsletter = request.POST.get('subscribed_newsletter') == "on"

            photographer_image = request.FILES.get('photographerimage')

            # Validate passwords
            if password != confirm_password:
                messages.error(request, "Passwords do not match.")
                return redirect('photographerreg')

            # Prevent duplicate email
            if Photographerreg.objects.filter(email=email).exists():
                messages.error(request, "Email already registered.")
                return redirect('photographerreg')

            # Convert works_completed and hourly_rate
            try:
                works_completed = int(works_completed) if works_completed else 0
            except ValueError:
                works_completed = 0

            try:
                hourly_rate = float(hourly_rate) if hourly_rate else None
            except (ValueError, TypeError):
                hourly_rate = None

            # Save photographer
            photographer = Photographerreg(
                fullname=fullname,
                brandname=brandname,
                email=email,
                phone=phone,
                password=password,
                confirmPassword=confirm_password,
                bio=bio,
                portfoliolink=portfoliolink,
                location=location,
                city=city,
                address=address,
                zipcode=zipcode,
                service_areas=service_areas,
                experience_years=experience_years,
                works_completed=works_completed,
                hourly_rate=hourly_rate,
                availability=availability,
                role=role,
                specialty=specialty,
                experience=experience,
                camera=camera,
                skills=skills,
                membership=membership,
                agreed_terms=agreed_terms,
                subscribed_newsletter=subscribed_newsletter,
                photographerimage=photographer_image
            )
            photographer.save()

            # Set session after registration
            request.session['userid'] = photographer.id
            request.session['photographer_id'] = photographer.id
            request.session['username'] = photographer.fullname
            request.session['userbrand'] = photographer.brandname
            request.session['useremail'] = photographer.email

            messages.success(request, "Registration successful! You are now logged in.")
            return redirect('user_login')

        except Exception as e:
            messages.error(request, f"An error occurred during registration: {str(e)}")
            return redirect('photographerreg')

    return render(request, "photographerreg.html")

def view_gallery(request):
    # Check if user is logged in as photographer
    if 'user_type' not in request.session or request.session['user_type'] != 'photographer':
        messages.error(request, "Please log in as a photographer to access the gallery.")
        return redirect('user_login')
    
    photographer_id = request.session.get('userid')
    photographer = get_object_or_404(Photographerreg, id=photographer_id)
    
    # Get only the current photographer's images
    gallery_images = GalleryImage.objects.filter(photographer=photographer, is_active=True).order_by('-uploaded_at')
    
    # Calculate stats for the current photographer only
    total_images = gallery_images.count()
    total_photographers = 1  # Only current photographer
    premium_count = gallery_images.filter(is_premium=True).count()
    
    return render(request, 'user_gallery.html', {
        'gallery_images': gallery_images,
        'total_images': total_images,
        'total_photographers': total_photographers,
        'premium_count': premium_count,
        'photographer': photographer
    })

def view_portfolio(request, photographer_id):
    """View portfolio - same as detail view"""
    photographer = get_object_or_404(Photographerreg, id=photographer_id)
    return render(request, 'photographer_detail.html', {'photographer': photographer})

def addimg(request):
    # Check if user is logged in as photographer
    if 'user_type' not in request.session or request.session['user_type'] != 'photographer':
        messages.error(request, "Please log in as a photographer to access this page.")
        return redirect('user_login')
    
    photographer_id = request.session.get('userid')
    photographer = get_object_or_404(Photographerreg, id=photographer_id)
    
    if request.method == "POST":
        try:
            # Get form data
            title = request.POST.get('title')
            description = request.POST.get('description')
            category = request.POST.get('category')
            image_file = request.FILES.get('image')
            price = request.POST.get('price')
            is_premium = request.POST.get('is_premium') == 'on'
            
            # Validate required fields
            if not title or not description or not category or not image_file:
                messages.error(request, "❌ Please fill all required fields.")
                return redirect('addimg')
            
            # Create new gallery image
            gallery_image = GalleryImage(
                photographer=photographer,
                title=title,
                description=description,
                category=category,
                image=image_file,
                price=price if price else None,
                is_premium=is_premium
            )
            gallery_image.save()
            
            messages.success(request, "🎉 Image successfully added to your premium gallery!")
            return redirect('addimg')
            
        except Exception as e:
            messages.error(request, f"❌ Error uploading image: {str(e)}")
    
    # GET request - show form with recent images
    recent_images = GalleryImage.objects.filter(photographer=photographer).order_by('-uploaded_at')[:8]
    
    return render(request, 'add_images.html', {
        'recent_images': recent_images,
        'photographer': photographer
    })

def delete_image(request, image_id):
    # Check if user is logged in as photographer
    if 'user_type' not in request.session or request.session['user_type'] != 'photographer':
        messages.error(request, "Please log in as a photographer.")
        return redirect('user_login')
    
    photographer_id = request.session.get('userid')
    
    try:
        image = get_object_or_404(GalleryImage, id=image_id, photographer_id=photographer_id)
        image.delete()
        messages.success(request, "🗑️ Image deleted successfully!")
    except Exception as e:
        messages.error(request, f"❌ Error deleting image: {str(e)}")
    
    return redirect('addimg')

# Add booking management views
def booking_list(request):
    """View all bookings for the photographer"""
    if 'user_type' not in request.session or request.session['user_type'] != 'photographer':
        messages.error(request, "Please log in as a photographer.")
        return redirect('user_login')
    
    photographer_id = request.session.get('userid')
    photographer = get_object_or_404(Photographerreg, id=photographer_id)
    
    bookings = Booking.objects.filter(photographer=photographer).order_by('-created_at')
    
    return render(request, 'booking_list.html', {
        'bookings': bookings,
        'photographer': photographer
    })

def update_booking_status(request, booking_id):
    """Update booking status"""
    if 'user_type' not in request.session or request.session['user_type'] != 'photographer':
        messages.error(request, "Please log in as a photographer.")
        return redirect('user_login')
    
    photographer_id = request.session.get('userid')
    
    if request.method == "POST":
        try:
            booking = get_object_or_404(Booking, id=booking_id, photographer_id=photographer_id)
            new_status = request.POST.get('status')
            if new_status in dict(Booking.STATUS_CHOICES):
                booking.status = new_status
                booking.save()
                messages.success(request, f"Booking status updated to {new_status}.")
        except Exception as e:
            messages.error(request, f"Error updating booking: {str(e)}")
    
    return redirect('booking_list')

def mark_booking_read(request, booking_id):
    """Mark booking as read"""
    if 'user_type' not in request.session or request.session['user_type'] != 'photographer':
        messages.error(request, "Please log in as a photographer.")
        return redirect('user_login')
    
    photographer_id = request.session.get('userid')
    
    try:
        booking = get_object_or_404(Booking, id=booking_id, photographer_id=photographer_id)
        booking.is_read = True
        booking.save()
    except Exception as e:
        messages.error(request, f"Error updating booking: {str(e)}")
    
    return redirect('booking_list')

#updating photographers
def edit_photographer(request, id):
    photographer = get_object_or_404(Photographerreg, id=id)
    return render(request, 'edit_photographer.html', {'photographer': photographer})

def update_photographer(request, id):
    photographer = get_object_or_404(Photographerreg, id=id)
    
    if request.method == 'POST':
        try:
            # Update basic fields
            photographer.fullname = request.POST.get('fullname')
            photographer.brandname = request.POST.get('brandname')
            photographer.email = request.POST.get('email')
            photographer.phone = request.POST.get('phone')
            photographer.location = request.POST.get('location')
            photographer.city = request.POST.get('city')
            photographer.address = request.POST.get('address')
            photographer.zipcode = request.POST.get('zipcode')
            photographer.service_areas = request.POST.get('service_areas')
            
            # Convert numeric fields safely
            try:
                photographer.works_completed = int(request.POST.get('works_completed', 0))
            except (ValueError, TypeError):
                photographer.works_completed = 0
                
            try:
                photographer.hourly_rate = float(request.POST.get('hourly_rate', 0))
            except (ValueError, TypeError):
                photographer.hourly_rate = 0.0
            
            photographer.availability = request.POST.get('availability')
            photographer.role = request.POST.get('role')
            photographer.specialty = request.POST.get('specialty')
            photographer.portfoliolink = request.POST.get('portfoliolink')
            photographer.bio = request.POST.get('bio')

            # Handle multiple choice fields
            cameras = request.POST.getlist('camera')
            photographer.camera = ', '.join(cameras)

            software_skills = request.POST.getlist('skills')
            photographer.skills = ', '.join(software_skills)

            # Handle image upload
            if 'photographerimage' in request.FILES:
                photographer.photographerimage = request.FILES['photographerimage']
            
            photographer.save()
            messages.success(request, "Profile updated successfully!")
            
            # Update session data if updating own profile
            if request.session.get('userid') == photographer.id:
                request.session['username'] = photographer.fullname
                request.session['userbrand'] = photographer.brandname
                request.session['useremail'] = photographer.email
            
            # Redirect to photographer profile page after successful update
            return redirect('photographer_profile', photographer_id=photographer.id)
            
        except Exception as e:
            messages.error(request, f"Error updating profile: {str(e)}")
            return render(request, 'edit_photographer.html', {'photographer': photographer})
    
    return render(request, 'edit_photographer.html', {'photographer': photographer})


def photographer_profile(request, photographer_id):
    photographer = get_object_or_404(Photographerreg, id=photographer_id)
    return render(request, 'photographer-profile.html', {'photographer': photographer})

# Add to photographers/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.models import User
from user_app.models import PhotographerProfile, Post
from .models import Photographerreg

def create_post(request):
    """Create a new post (for photographers)"""
    # Check if user is logged in as photographer
    if 'user_type' not in request.session or request.session['user_type'] != 'photographer':
        messages.error(request, "Please log in as a photographer to create posts.")
        return redirect('user_login')
    
    photographer_id = request.session.get('userid')
    if not photographer_id:
        messages.error(request, "Please log in as a photographer.")
        return redirect('user_login')
    
    photographer = get_object_or_404(Photographerreg, id=photographer_id)
    
    try:
        photographer_profile = PhotographerProfile.objects.get(photographer=photographer)
    except PhotographerProfile.DoesNotExist:
        # Create photographer profile if it doesn't exist
        try:
            user = User.objects.get(email=photographer.email)
        except User.DoesNotExist:
            # Create new user
            username = photographer.email.split('@')[0]
            # Ensure username is unique
            counter = 1
            original_username = username
            while User.objects.filter(username=username).exists():
                username = f"{original_username}{counter}"
                counter += 1
            
            user = User.objects.create(
                username=username,
                email=photographer.email,
                first_name=photographer.fullname.split()[0] if photographer.fullname else '',
            )
            user.set_unusable_password()  # Since photographers have separate auth
            user.save()
        
        photographer_profile = PhotographerProfile.objects.create(
            user=user,
            photographer=photographer,
            profile_image=photographer.photographerimage,
            bio=photographer.bio,
            location=f"{photographer.city}, {photographer.location}" if photographer.city and photographer.location else photographer.location or photographer.city
        )
    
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
            return redirect('photographer_profile', photographer_id=photographer.id)
        else:
            messages.error(request, "Please select an image.")
    
    return render(request, 'create_post.html', {
        'photographer': photographer
    })


def followed_photographers(request):
    """List all photographers the logged-in user follows"""
    user_email = request.session.get('useremail')
    if not user_email:
        messages.error(request, "Please log in to view followed photographers.")
        return redirect('user_login')

    try:
        user = User.objects.get(email=user_email)
    except User.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('user_login')

    # Get all followed photographers with proper data
    followed = Follow.objects.filter(follower=user).select_related(
        'following_photographer__user'
    )
    
    # Add photographer data to each follow object
    for follow in followed:
        try:
            # Try to get the photographer associated with this profile
            photographer = Photographerreg.objects.filter(
                email=follow.following_photographer.user.email
            ).first()
            follow.photographer_obj = photographer
        except:
            follow.photographer_obj = None

    context = {
        'followed_photographers': followed
    }
    return render(request, 'followed_photographers.html', context)
