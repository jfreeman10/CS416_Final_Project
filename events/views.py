from datetime import datetime
import requests
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.urls import reverse
from urllib.parse import urlencode
from .models import Comment
from .forms import CommentForm

def index(request):
    classification = request.GET.get('classification', '').strip()
    city = request.GET.get('city', '').strip()
    events = []
    error = ''
    searched = 'classification' in request.GET

    if searched:
        if classification == '':
            error = 'Search term cannot be empty. Please enter a search term.'
        elif city == '':
            error = 'City cannot be empty. Please enter a city.'
        elif not settings.TICKETMASTER_API_KEY:
            error = 'Ticketmaster API key is not configured.'
        else:
            url = 'https://app.ticketmaster.com/discovery/v2/events.json'
            params = {
                'apikey': settings.TICKETMASTER_API_KEY,
                'classificationName': classification,
                'city': city,
                'sort': 'date,asc'
            }

            try:
                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()
                embedded = data.get('_embedded', {})

                for event in embedded.get('events', []):
                    image_url = ''
                    largest_size = 0

                    for image in event.get('images', []):
                        size = image.get('width', 0) * image.get('height', 0)
                        if size > largest_size:
                            largest_size = size
                            image_url = image.get('url', '')

                    event_embedded = event.get('_embedded', {})
                    venues = event_embedded.get('venues', [])
                    venue = {}
                    if venues:
                        venue = venues[0]

                    address = venue.get('address', {})
                    venue_city = venue.get('city', {})
                    state = venue.get('state', {})
                    dates = event.get('dates', {})
                    start = dates.get('start', {})

                    date = 'Date TBA'
                    if start.get('localDate'):
                        date = datetime.strptime(start['localDate'], '%Y-%m-%d')
                        date = date.strftime('%a %b %d %Y')

                    time = 'Time TBA'
                    if start.get('localTime'):
                        time = datetime.strptime(start['localTime'], '%H:%M:%S')
                        time = time.strftime('%I:%M %p').lstrip('0')

                    events.append({
                        'id': event.get('id', ''),
                        'name': event.get('name', ''),
                        'image': image_url,
                        'date': date,
                        'time': time,
                        'venue': venue.get('name', ''),
                        'address': address.get('line1', ''),
                        'city': venue_city.get('name', ''),
                        'state': state.get('name', ''),
                        'url': event.get('url', '')
                    })
            except (requests.RequestException, ValueError):
                error = 'Unable to load events. Please try again.'
                events = []

    context = {
        'classification': classification,
        'city': city,
        'events': events,
        'error': error,
        'searched': searched
    }
    return render(request, 'events/index.html', context)



def comments(request, event_id):
    event_name = request.GET.get('name', '')[:255]
    saved_comments = Comment.objects.filter(event_id=event_id).order_by('-created_at')
    if saved_comments.exists():
        event_name = saved_comments.first().event_name

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid() and event_name:
            if not request.session.session_key:
                request.session.create()
            comment = form.save(commit=False)
            comment.event_id = event_id
            comment.event_name = event_name
            comment.owner_session = request.session.session_key
            comment.save()
            return redirect(comment_page(event_id, event_name))
    else:
        form = CommentForm()

    return render(request, 'events/comments.html', {
        'event_name': event_name,
        'comments': saved_comments,
        'form': form,
        'owner_session': request.session.session_key
    })


def comment_page(event_id, event_name):
    return reverse('comments', args=[event_id]) + '?' + urlencode({'name': event_name})


def edit_comment(request, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id)
    if not request.session.session_key or comment.owner_session != request.session.session_key:
        return HttpResponseForbidden('You can only edit your own comments.')

    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            return redirect(comment_page(comment.event_id, comment.event_name))
    else:
        form = CommentForm(instance=comment)

    return render(request, 'events/edit.html', {'form': form, 'comment': comment})


def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, pk=comment_id)
    if not request.session.session_key or comment.owner_session != request.session.session_key:
        return HttpResponseForbidden('You can only delete your own comments.')

    if request.method == 'POST':
        event_id = comment.event_id
        event_name = comment.event_name
        comment.delete()
        return redirect(comment_page(event_id, event_name))

    return render(request, 'events/delete.html', {'comment': comment})
