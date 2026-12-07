from unittest.mock import patch
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from .models import Comment


class EventTests(TestCase):
    @override_settings(TICKETMASTER_API_KEY='test-key')
    @patch('events.views.requests.get')
    def test_event_search(self, get):
        get.return_value.json.return_value = {'_embedded': {'events': [{
            'id': 'event1', 'name': 'Example concert',
            'images': [{'width': 100, 'height': 100, 'url': 'https://example.com/small.jpg'},
                       {'width': 200, 'height': 200, 'url': 'https://example.com/large.jpg'}],
            'dates': {'start': {'localDate': '2026-12-10', 'localTime': '20:00:00'}}
        }]}}
        response = self.client.get(reverse('index'), {'classification': 'Music', 'city': 'Hartford'})
        self.assertContains(response, 'Example concert')
        self.assertContains(response, 'large.jpg')
        self.assertContains(response, '8:00 PM')
        self.assertEqual(get.call_args.kwargs['params']['sort'], 'date,asc')

    def test_comment_crud(self):
        url = reverse('comments', args=['event1']) + '?name=Example+concert'
        self.client.post(url, {'text': 'Great event!'})
        comment = Comment.objects.get(event_id='event1')
        self.assertContains(self.client.get(url), 'Great event!')
        edit = reverse('edit_comment', args=[comment.pk])
        delete = reverse('delete_comment', args=[comment.pk])
        self.assertEqual(Client().post(edit, {'text': 'Not mine'}).status_code, 403)
        self.client.post(edit, {'text': 'Updated comment'})
        comment.refresh_from_db()
        self.assertEqual(comment.text, 'Updated comment')
        self.assertEqual(Client().post(delete).status_code, 403)
        self.client.get(delete)
        self.assertTrue(Comment.objects.filter(pk=comment.pk).exists())
        self.client.post(delete)
        self.assertFalse(Comment.objects.filter(pk=comment.pk).exists())
