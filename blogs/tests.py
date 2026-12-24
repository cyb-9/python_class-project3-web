from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import BlogPost


class PublicIndexTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user(username='author')

    def test_empty_index_is_public(self):
        response = self.client.get(reverse('blogs:index'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '还没有文章')

    def test_all_authors_visible_in_chronological_order(self):
        other = get_user_model().objects.create_user(username='another')
        newer = BlogPost.objects.create(title='较晚文章', text='第二篇', owner=other)
        older = BlogPost.objects.create(title='较早文章', text='第一篇', owner=self.owner)
        BlogPost.objects.filter(pk=older.pk).update(
            date_added=timezone.now() - timedelta(days=1)
        )
        response = self.client.get(reverse('blogs:index'))
        self.assertEqual(list(response.context['posts']), [older, newer])
        self.assertContains(response, 'author')
        self.assertContains(response, 'another')

    def test_article_html_is_escaped(self):
        BlogPost.objects.create(
            title='<script>alert(1)</script>', text='<img src=x onerror=alert(1)>',
            owner=self.owner,
        )
        response = self.client.get(reverse('blogs:index'))
        self.assertContains(response, '&lt;script&gt;')
        self.assertNotContains(response, '<script>')
        self.assertNotContains(response, '<img src=x')


class BlogPostAdminTests(TestCase):
    def setUp(self):
        users = get_user_model()
        self.admin = users.objects.create_superuser('admin', password='Test-password-937!')
        self.staff = users.objects.create_user('writer', is_staff=True)
        self.staff.user_permissions.add(*Permission.objects.filter(
            content_type__app_label='blogs',
            codename__in=['add_blogpost', 'change_blogpost', 'view_blogpost'],
        ))
        self.add_url = reverse('admin:blogs_blogpost_add')

    def test_anonymous_admin_creation_requires_login(self):
        response = self.client.post(self.add_url, {'title': 'test', 'text': 'test'})
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('admin:login'), response.url)
        self.assertFalse(BlogPost.objects.exists())

    def test_admin_creation_assigns_current_user_and_publishes(self):
        self.client.force_login(self.admin)
        response = self.client.post(self.add_url, {
            'title': '后台发布文章', 'text': '第一行\n第二行',
            'owner': self.staff.pk, '_save': '保存',
        })
        self.assertEqual(response.status_code, 302)
        post = BlogPost.objects.get()
        self.assertEqual(post.owner, self.admin)
        self.client.logout()
        self.assertContains(self.client.get(reverse('blogs:index')), '后台发布文章')

    def test_blank_content_cannot_be_saved(self):
        self.client.force_login(self.admin)
        response = self.client.post(self.add_url, {'title': ' ', 'text': ' '})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['adminform'].form.errors)
        self.assertFalse(BlogPost.objects.exists())

    def test_staff_cannot_edit_another_authors_post(self):
        post = BlogPost.objects.create(title='原始标题', text='原始正文', owner=self.admin)
        self.client.force_login(self.staff)
        url = reverse('admin:blogs_blogpost_change', args=[post.pk])
        self.assertNotEqual(self.client.get(url).status_code, 200)
        response = self.client.post(url, {'title': '篡改', 'text': '篡改', '_save': '保存'})
        self.assertNotEqual(response.status_code, 200)
        post.refresh_from_db()
        self.assertEqual(post.title, '原始标题')
        self.assertEqual(post.owner, self.admin)

    def test_edit_keeps_original_author(self):
        post = BlogPost.objects.create(title='原始标题', text='原始正文', owner=self.staff)
        self.client.force_login(self.admin)
        response = self.client.post(
            reverse('admin:blogs_blogpost_change', args=[post.pk]),
            {'title': '更新标题', 'text': '更新正文', '_save': '保存'},
        )
        self.assertEqual(response.status_code, 302)
        post.refresh_from_db()
        self.assertEqual(post.owner, self.staff)
        self.assertEqual(post.title, '更新标题')
