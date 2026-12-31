from ast import If
from re import I
import stat

from django.contrib import messages
from django.db.models import Q
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden, request
from django.shortcuts import redirect, render,  get_object_or_404
import requests
from offers.forms import ContactForm, OfferForm, OfferReviewForm
from offers.models import Offer, Category, OfferReview
from django.contrib.auth.decorators import login_required
from .models import SwapRequest
import os
from dotenv import load_dotenv
from django.db.models import Avg, Count, FloatField
from django.db.models.functions import Coalesce



def index(request: HttpRequest):

   
    return render(request, 'offers/home.html')



def about(request: HttpRequest):


    return render(request, 'offers/about.html')



def offers_view_list(request: HttpRequest, source : str | None = None ) -> HttpResponse:

    
    if request.user.is_authenticated:
    

        if source == 'link_a':


            offers = Offer.objects.filter(author=request.user).annotate(
            avg_rating=Coalesce(Avg("reviews__rating"), 0.0, output_field=FloatField()), review_count=Count("reviews"),).order_by("-avg_rating")
            
            return render(request, 'offers/offers_list.html', {'offers': offers, 'source': source})
   

        elif source == 'link_b':


            offers = Offer.objects.exclude(Q(author=request.user) | Q(status__in=['draft', 'pending', 'rejected'])).annotate(
            avg_rating=Coalesce(Avg("reviews__rating"), 0.0, output_field=FloatField()),review_count=Count("reviews"),).order_by("-avg_rating")

    

            if request.user.is_authenticated:
                has_requested = SwapRequest.objects.filter(
                    sender=request.user,
                    status__in=['pending', 'accepted', 'completed']
                ).exists()

                has_requested = set(
    SwapRequest.objects.filter(sender=request.user).values_list("requested_skill", flat=True)
)

                         
  
            return render(request, 'offers/offers_list.html', {'offers': offers,  'source': source, 'has_requested': has_requested})
            

        else:
            
            offers = Offer.objects.filter(author=request.user).annotate(
            avg_rating=Coalesce(Avg("reviews__rating"), 0.0, output_field=FloatField()),review_count=Count("reviews"),).order_by("-avg_rating") 
            return render(request, 'offers/offers_list.html', {'offers': offers, 'source': source})


    else:

        if source == 'link_a':

            return HttpResponseForbidden("You must sign in to see your offers")
            

        else: 
            

            offers = Offer.objects.filter(status='published').annotate(
            avg_rating=Coalesce(Avg("reviews__rating"), 0.0, output_field=FloatField()),review_count=Count("reviews"),).order_by("-avg_rating")

     
            return render(request, 'offers/offers_list.html', {'offers': offers})
    


@login_required
def offers_detail (request: HttpRequest, offer_id: int) -> HttpResponse:


    offer = Offer.objects.filter(pk=offer_id).annotate(
            avg_rating=Coalesce(Avg("reviews__rating"), 0.0, output_field=FloatField()),review_count=Count("reviews"),).first()
    

    reviews = OfferReview.objects.all()
         

    print(f"user: {request.user}")
   
    
    if SwapRequest.objects.filter(requested_skill=offer, sender=request.user, status='Completed').exists():
        
        print(f"user1: {request.user}")
       
        if OfferReview.objects.filter(offer=offer, reviewer=request.user).exists():
            messages.warning(request, "you have already reviewed this offer.")
            print(f"user2: {request.user}")
            return render(request, 'offers/offer_detail.html', {'offer': offer, 'reviews': reviews})
        
        
        if request.method == "POST":

            print(f"user3: {request.user}")
            form = OfferReviewForm(request.POST) 
            if form.is_valid():
                review = form.save(commit=False)
                review.offer = offer
                review.reviewer = request.user
                review.save()
                messages.success(request, "thank you for your review!") 
               
                return render(request, 'offers/offer_detail.html', {'offer': offer, 'reviews': reviews})
      
           

        else:

            form = OfferReviewForm()
            print(f"user4: {request.user}")

            return render(request, 'offers/offer_detail.html', {'offer': offer, 'form': form})


    return render(request, 'offers/offer_detail.html',{"offer": offer, 'reviews': reviews})







@login_required
def offers_create (
        request: HttpRequest
) -> HttpResponse:
    if request.method == 'POST':
        form = OfferForm(request.POST, request.FILES)
        if form.is_valid():
            offer = form.save(commit=False)
            offer.author = request.user
            offer.save()
            form.save_m2m()
            messages.success(request, "Offer created")            
            return redirect('offers:offers_detail', offer_id=offer.pk)
    else:
        form = OfferForm()


    return render(request, 'offers/offer_create.html', {'form': form})


@login_required
def offers_update(
        request: HttpRequest,
        offer_id: int, source : str | None = None 
) -> HttpResponse:
    offer = get_object_or_404(Offer, pk=offer_id)
   
    if offer.author != request.user:
    
        return HttpResponseForbidden("You can only edit offers owned by yourself")
    
    if request.method == 'POST':
        form = OfferForm(request.POST, instance=offer)
        if form.is_valid():
            form.save()
            offer.status='draft'
            offer.save()
            messages.success(request, "Offer updated")
            print("edit")
            return redirect ('offers:offers_detail', offer_id=offer.pk)
      
    else:
        form = OfferForm(instance=offer)
    return render(request, 'offers/offer_create.html', {'form': form,  'source': source})

            


@login_required
def offers_delete (

    request: HttpRequest,
    offer_id: int
) -> HttpResponse:
    offer = get_object_or_404(Offer, pk=offer_id)
    if offer.author != request.user:
    
        return HttpResponseForbidden("You can only delete offers owned by yourself")

    if request.method == 'POST':
        offer.delete()
        messages.success(request, "Offer deleted")
        return redirect('offers:offers_list')
    return render(request, 'offers/offer_delete.html', {'offer': offer})





@login_required
def send_swap_request(request, offer_id, source):
  
    if request.method == 'POST':
       
        offer = get_object_or_404(Offer, id=offer_id)
        
        receiver = offer.author
        
        if source == 'sr':
            
            SwapRequest.objects.create(

                sender=request.user,
                receiver=receiver,
                requested_skill=offer
    
            )


        elif source == 'cr':

            
            SwapRequest.objects.filter(

                sender=request.user,
                receiver=receiver,
                requested_skill=offer
         
    
            ).delete()


        
        if request.user.is_authenticated:

            has_requested = SwapRequest.objects.filter(
                sender=request.user,
                status__in=['pending', 'accepted', 'completed']
            ).exists()

            has_requested = set(SwapRequest.objects.filter(sender=request.user).values_list("requested_skill", flat=True))




        
        source = 'link_b'

        offers = Offer.objects.exclude(author=request.user)

        return render (request, 'offers/offers_list.html', {'offers': offers, 'has_requested': has_requested,  'source': source})
  



@login_required

def get_swap_request(request):


    requests = SwapRequest.objects.filter(receiver=request.user)


    return render(request, 'offers/requests.html', {'requests': requests}) 





@login_required
def update_request_status(request, pk, status):

    req_obj = get_object_or_404(SwapRequest, pk=pk)

    req_obj.status = status

    req_obj.save()

    
    requests = SwapRequest.objects.filter(receiver=request.user)


    return render(request, 'offers/requests.html', {'requests': requests}) 






@login_required
def delete_swap_request(request, request_id):


    request = SwapRequest.objects.filter(id=request_id)

    request.delete()


    return redirect('offers:requests')


