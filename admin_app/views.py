from django.shortcuts import render, redirect, get_object_or_404
from .models import *
from user_app.models import*
from photographers.models import*
from admin_app.models import*
from django.contrib import messages
from django.db.models import Avg, Sum


from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Avg, Count
from user_app.models import Post, PhotographerProfile
from user_app.models import Userreg, Booking, Review
from admin_app.models import Profiles, CommunityGallery
from photographers.models import Photographerreg

def adminindex(request):
    gallery_items = CommunityGallery.objects.all().order_by('-created_at')
    total_users = Userreg.objects.count()
    total_photographers = Photographerreg.objects.count()
    total_bookings = Booking.objects.count()
    unread_messages = Booking.objects.filter(status='pending').count()
    
    avg_rating = Profiles.objects.aggregate(avg=Avg('rating'))['avg'] or 0
    total_reviews = Review.objects.count()
    
    # Get recent posts for admin feed
    recent_posts = Post.objects.all().select_related(
        'photographer',
        'photographer__user',
        'photographer__photographer'
    ).prefetch_related(
        'likes',
        'comments'
    ).order_by('-created_at')[:10]  # Last 10 posts
    
    # Get post statistics
    total_posts = Post.objects.count()
    
    # FIXED: Use 'posts' instead of 'post' and check for posts existence
    active_photographers = PhotographerProfile.objects.filter(
        posts__isnull=False
    ).distinct().count()
    
    # FIXED: Use 'posts' instead of 'post' for annotation
    top_photographers = PhotographerProfile.objects.annotate(
        post_count=Count('posts')
    ).filter(post_count__gt=0).order_by('-post_count')[:5]
    
    context = {
        'gallery_items': gallery_items,
        'total_users': total_users,
        'total_photographers': total_photographers,
        'total_bookings': total_bookings,
        'avg_rating': avg_rating,
        'unread_messages': unread_messages,
        'total_reviews': total_reviews,
        # Add feed-related data
        'recent_posts': recent_posts,
        'total_posts': total_posts,
        'active_photographers': active_photographers,
        'top_photographers': top_photographers,
    }
    return render(request, 'admin_dash.html', context)

# def admin_feed(request):
#     return render(request, 'admin_feed.html')

# def admin_captures(request):
#     return render(request, 'admin_captures.html')

# Create your views here.
# def adminindex(request):
#     return render(request,'admin_dash.html')


def add_profile(request):
    return render(request,'add_portfolio.html')

def save_profile(request):
    if request.method == "POST":
        brand_name = request.POST.get('brand_name')
        name = request.POST.get('name')
        skills = request.POST.get('skills')
        experience = request.POST.get('experience', '0-1')
        is_verified = 'verified' in request.POST
        device_name = request.POST.get('device_name')
        device_count = request.POST.get('device_count')
        location = request.POST.get('location')
        about = request.POST.get('about')
        portfolio = request.POST.get('portfolio')
        profile_image = request.FILES.get('profile_image')
        rating = request.POST.get('rating', 0.0)
        profile, created = Profiles.objects.get_or_create(
            name=name,  # Use a unique identifier like name or brand_name
            defaults={
                'brand_name': brand_name, 
                'skills': skills,
                'experience': experience,
                'is_verified': is_verified,
                'device_name': device_name,
                'device_count': device_count,
                'location': location,
                'about': about,
                'portfolio': portfolio,
                'profile_image': profile_image,
                'rating': rating,
            }
        )
        
        if created:
            messages.success(request, "Profile created successfully!")
        else:
            messages.warning(request, "Profile already exists!")
        
    return redirect('add_profile')


def profile_table(request):
    data = Profiles.objects.all()
    return render(request, 'profile_list.html', {'data':data})

def edit_profile(request, id):
    data = Profiles.objects.get(id=id) 
    return render(request, 'edit_portfolio.html', {'i': data})

def update_profile(request, id):
    profile = Profiles.objects.get(id=id)
    if request.method == "POST":
        profile.brand_name = request.POST.get("brand_name")
        profile.name = request.POST.get("name")
        profile.skills = request.POST.get("skills")
        profile.experience = request.POST.get("experience", '0-1')
        profile.is_verified = 'verified' in request.POST
        profile.device_name = request.POST.get("device_name")
        profile.device_count = request.POST.get("device_count")
        profile.location = request.POST.get("location")
        profile.about = request.POST.get("about")
        profile.portfolio = request.POST.get("portfolio")
        profile.rating = request.POST.get("rating", 0.0)
        if 'profile_image' in request.FILES:
            profile.profile_image = request.FILES['profile_image']
        profile.save()
        return redirect("profile_table")
    return render(request, "edit_portfolio.html", {"i": profile})

def delete_profile(request, id):
    Profiles.objects.filter(id=id).delete()
    messages.success(request, "Profile deleted successfully! ✅")
    return redirect('profile_table')

def user_list(request):
    data = Userreg.objects.all()
    return render(request, 'user_list.html', {'data':data})

def delete_user(request, id):
    Userreg.objects.filter(id=id).delete()
    messages.success(request, "Profile deleted successfully! ✅")
    return redirect('user_list')

def photographerslist(request):
    photographer = Photographerreg.objects.all()
    return render(request,'photographers_list.html',{'photographer':photographer})

# def delete_photographer(request, id):
#     Photographerreg.objects.filter(id=id).delete()
#     messages.success(request, "Profile deleted successfully! ✅")
#     return redirect('photographerslist')
def delete_photographer(request, id):
    """Delete a photographer from the system"""
    try:
        photographer = get_object_or_404(Photographerreg, id=id)
        photographer_name = photographer.fullname
        photographer.delete()
        messages.success(request, f"Photographer '{photographer_name}' deleted successfully! ✅")
    except Exception as e:
        messages.error(request, f"Error deleting photographer: {str(e)}")
    
    return redirect('photographerslist')


def promotion_gallery(request):
    """View to display the promotion gallery admin page"""
    gallery_items = CommunityGallery.objects.filter(is_active=True).order_by('-created_at')
    total_images = gallery_items.count()
    
    # Count unique photographers
    photographers_count = CommunityGallery.objects.filter(is_active=True).values('photographer_name').distinct().count()
    
    context = {
        'gallery_items': gallery_items,
        'total_images': total_images,
        'photographers_count': photographers_count,
    }
    return render(request, 'promotion_gallery.html', context)

def save_gallery_image(request):
    """View to save gallery images from the admin form"""
    if request.method == "POST":
        try:
            title = request.POST.get('title')
            description = request.POST.get('description')
            category = request.POST.get('category')
            photographer_name = request.POST.get('photographer_name')
            layout_class = request.POST.get('layout_class', 'square')
            image_file = request.FILES.get('image')
            
            # Create new gallery item
            gallery_item = CommunityGallery(
                title=title,
                description=description,
                category=category,
                photographer_name=photographer_name,
                layout_class=layout_class,
                image=image_file
            )
            gallery_item.save()
            
            messages.success(request, "Image successfully added to community gallery!")
            
        except Exception as e:
            messages.error(request, f"Error saving image: {str(e)}")
    
    return redirect('promotion_gallery')

def delete_gallery_image(request, id):
    gallery_item = get_object_or_404(CommunityGallery, id=id)
    gallery_item.delete()
    messages.success(request, "Gallery image deleted successfully!")
    return redirect('promotion_gallery')


def admin_all_bookings(request):
    bookings = Booking.objects.select_related('photographer').all().order_by('-created_at')
    return render(request, 'all_bookings.html', {'bookings': bookings})
