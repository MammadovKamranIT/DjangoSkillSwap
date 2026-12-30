from django.conf import settings
from django.db import models
from cloudinary.models import CloudinaryField
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db.models import Avg


class Category(models.Model):

    name = models.CharField(max_length=100, unique = True)
    slug = models.SlugField(max_length=100, unique = True)

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def __str__(self):
        return self.name 
    

class Tag(models.Model):
        name = models.CharField(max_length=100, unique = True)
        class Meta:
            verbose_name = 'Tag'
            verbose_name_plural = 'Tags'
            ordering = ['name']

        def __str__(self):
            return self.name





class Offer(models.Model):
    
    STATUS_CHOICES = [
        ('draft','Draft'),
        ('pending', 'Pending'),
        ('published', 'Published'),
        ('rejected', 'Rejected'),
    ]
    title = models.CharField(max_length=100)
    content = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
    )

 

    created_at = models.DateTimeField(auto_now_add = True)
    updated_at = models.DateTimeField(auto_now = True)
    
    level = models.CharField(
        max_length=20,
        choices=[
            
            ('Beginner', 'Beginner'), 
            ('Intermediate','Intermediate'),
            ('Advanced','Advanced'),
            
            ],

        default='Beginner',
    )

    format = models.CharField(
        max_length=20,
        choices=[
            ('Online','Online'), 
            ('Offline', 'Offline'), ],
        default='Online',
    )


    category = models.ForeignKey(
    Category,
    on_delete=models.PROTECT,
    related_name = 'offers',
    verbose_name='Категория',)


    tags = models.ManyToManyField(

        Tag,
        related_name = 'offers',
        verbose_name='Теги',
            
    )

    author = models.ForeignKey(

        settings.AUTH_USER_MODEL,
        on_delete = models.CASCADE,
        related_name='offers',
        verbose_name='Автор',
            
          
    )


    offer_image = CloudinaryField('image', folder='profile_pics/', blank=True, null=True)



    class Meta:
        verbose_name = 'Offer'
        verbose_name_plural = 'Offers'
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    

         
class OfferReview(models.Model):

    offer = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name="reviews")
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    
    class Meta:
        unique_together = ("offer", "reviewer")  # One review per user per offer
   


class SwapRequest(models.Model):

    STATUS_CHOICES = [

        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
        ('canselled', 'Canselled'),

    ]
  

    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_requests')
    receiver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_requests')
    offered_skill = models.CharField(max_length=100)
    requested_skill = models.ForeignKey(Offer, on_delete=models.CASCADE, related_name='wanted_in')

    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['sender', 'requested_skill'],   name="unique_offer_user_review")]
        verbose_name = 'SwapRequest'
        verbose_name_plural = 'SwapRequests'



    def __str__(self):
        return f"{self.sender} ↔ {self.receiver} ({self.get_status_display()})"

