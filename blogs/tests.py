from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import Client, TestCase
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


class AccountTests(TestCase):
    password = 'Journal-test-73!River'

    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user('reader', password=cls.password)

    def test_registration_creates_ordinary_user_and_logs_in(self):
        response = self.client.post(reverse('blogs:register'), {
            'username': 'new_writer', 'password1': self.password,
            'password2': self.password,
        })
        self.assertRedirects(response, reverse('blogs:index'))
        user = get_user_model().objects.get(username='new_writer')
        self.assertTrue(user.check_password(self.password))
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)

    def test_invalid_registration_does_not_create_user(self):
        for data, field in [
            ({'username': 'reader', 'password1': self.password, 'password2': self.password}, 'username'),
            ({'username': 'new', 'password1': self.password, 'password2': 'different'}, 'password2'),
            ({'username': 'new', 'password1': '123', 'password2': '123'}, 'password2'),
        ]:
            with self.subTest(field=field, username=data['username']):
                response = self.client.post(reverse('blogs:register'), data)
                self.assertEqual(response.status_code, 200)
                self.assertIn(field, response.context['form'].errors)
                self.assertEqual(get_user_model().objects.count(), 1)
                self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_and_post_logout(self):
        response = self.client.post(reverse('blogs:login'), {
            'username': 'reader', 'password': self.password,
        })
        self.assertRedirects(response, reverse('blogs:index'))
        self.assertIn('_auth_user_id', self.client.session)
        self.assertEqual(self.client.get(reverse('blogs:logout')).status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)
        response = self.client.post(reverse('blogs:logout'))
        self.assertRedirects(response, reverse('blogs:index'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_wrong_password_does_not_authenticate(self):
        response = self.client.post(reverse('blogs:login'), {
            'username': 'reader', 'password': 'incorrect',
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].non_field_errors())
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_returns_to_requested_editor(self):
        target = reverse('blogs:new_post')
        response = self.client.get(target)
        self.assertRedirects(response, reverse('blogs:login') + '?next=' + target)
        response = self.client.post(reverse('blogs:login'), {
            'username': 'reader', 'password': self.password, 'next': target,
        })
        self.assertRedirects(response, target)

    def test_login_rejects_external_redirect(self):
        response = self.client.post(reverse('blogs:login'), {
            'username': 'reader', 'password': self.password,
            'next': 'https://example.com/outside',
        })
        self.assertRedirects(response, reverse('blogs:index'))


class FrontendPostTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = get_user_model().objects.create_user('author')
        cls.other = get_user_model().objects.create_user('other')
        cls.post = BlogPost.objects.create(
            title='原始标题', text='原始正文', owner=cls.author,
        )

    def setUp(self):
        self.new_url = reverse('blogs:new_post')
        self.edit_url = reverse('blogs:edit_post', args=[self.post.pk])

    def test_anonymous_get_and_post_require_login(self):
        for url in [self.new_url, self.edit_url]:
            for method in [self.client.get, self.client.post]:
                with self.subTest(url=url, method=method.__name__):
                    response = method(url, {'title': '改写', 'text': '改写'})
                    self.assertEqual(response.status_code, 302)
                    self.assertTrue(response.url.startswith(reverse('blogs:login') + '?next='))
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, '原始标题')
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_create_ignores_forged_owner_and_date(self):
        self.client.force_login(self.author)
        self.assertEqual(self.client.get(self.new_url).status_code, 200)
        response = self.client.post(self.new_url, {
            'title': '新文章', 'text': '第一行\n第二行',
            'owner': self.other.pk, 'date_added': '2000-01-01',
        })
        self.assertRedirects(response, reverse('blogs:index'))
        post = BlogPost.objects.get(title='新文章')
        self.assertEqual(post.owner, self.author)
        self.assertGreater(post.date_added, timezone.now() - timedelta(minutes=1))
        self.client.logout()
        self.assertContains(self.client.get(reverse('blogs:index')), '新文章')

    def test_author_can_edit_and_ownership_and_date_are_unchanged(self):
        self.client.force_login(self.author)
        response = self.client.get(self.edit_url)
        self.assertEqual(response.context['form'].initial['title'], '原始标题')
        date_added = self.post.date_added
        response = self.client.post(self.edit_url, {
            'title': '修改标题', 'text': '修改正文', 'owner': self.other.pk,
            'date_added': '2000-01-01',
        })
        self.assertRedirects(response, reverse('blogs:index'))
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, '修改标题')
        self.assertEqual(self.post.text, '修改正文')
        self.assertEqual(self.post.owner, self.author)
        self.assertEqual(self.post.date_added, date_added)

    def test_other_user_cannot_get_or_post_edit_form(self):
        self.client.force_login(self.other)
        for data in [{'title': '篡改', 'text': '篡改'}, {'title': '', 'text': ''}]:
            with self.subTest(data=data):
                response = self.client.post(self.edit_url, data)
                self.assertEqual(response.status_code, 403)
                self.assertNotIn('form', response.context)
        self.assertEqual(self.client.get(self.edit_url).status_code, 403)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, '原始标题')
        self.assertEqual(self.post.text, '原始正文')
        self.assertEqual(self.post.owner, self.author)

    def test_even_superuser_must_own_post_in_frontend(self):
        admin = get_user_model().objects.create_superuser('site_admin')
        self.client.force_login(admin)
        self.assertEqual(self.client.get(self.edit_url).status_code, 403)
        self.assertEqual(self.client.post(self.edit_url, {
            'title': '篡改', 'text': '篡改',
        }).status_code, 403)

    def test_edit_link_only_visible_to_author(self):
        for user, visible in [(None, False), (self.other, False), (self.author, True)]:
            with self.subTest(user=user):
                self.client.logout()
                if user:
                    self.client.force_login(user)
                response = self.client.get(reverse('blogs:index'))
                self.assertContains(response, '原始标题')
                if visible:
                    self.assertContains(response, self.edit_url)
                else:
                    self.assertNotContains(response, self.edit_url)

    def test_invalid_content_does_not_create_or_change_posts(self):
        self.client.force_login(self.author)
        for url in [self.new_url, self.edit_url]:
            for data in [
                {'title': ' ', 'text': ' '},
                {'title': 'x' * 201, 'text': '保留正文'},
                {'title': '保留标题', 'text': ''},
            ]:
                with self.subTest(url=url, data=data):
                    response = self.client.post(url, data)
                    self.assertEqual(response.status_code, 200)
                    self.assertTrue(response.context['form'].errors)
                    self.assertEqual(BlogPost.objects.count(), 1)
                    self.post.refresh_from_db()
                    self.assertEqual(self.post.title, '原始标题')

    def test_missing_article_returns_404(self):
        self.client.force_login(self.author)
        url = reverse('blogs:edit_post', args=[self.post.pk + 100])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url, {'title': '新', 'text': '新'}).status_code, 404)


class CsrfTests(TestCase):
    def test_complete_frontend_journey_with_rendered_csrf_forms(self):
        """Exercise the rendered forms with CSRF checking enabled throughout."""
        client = Client(enforce_csrf_checks=True)
        password = 'Campus-Journal-84!Blue'

        def token():
            return client.cookies['csrftoken'].value

        register_url = reverse('blogs:register')
        self.assertContains(client.get(register_url), 'csrfmiddlewaretoken')
        response = client.post(register_url, {
            'username': 'campus_author', 'password1': password, 'password2': password,
            'csrfmiddlewaretoken': token(),
        })
        self.assertRedirects(response, reverse('blogs:index'))
        new_url = reverse('blogs:new_post')
        self.assertContains(client.get(new_url), 'csrfmiddlewaretoken')
        response = client.post(new_url, {
            'title': '校园里的新发现', 'text': '从课堂外的小事开始记录。',
            'csrfmiddlewaretoken': token(),
        })
        self.assertRedirects(response, reverse('blogs:index'))
        post = BlogPost.objects.get()
        edit_url = reverse('blogs:edit_post', args=[post.pk])
        self.assertContains(client.get(edit_url), '校园里的新发现')
        response = client.post(edit_url, {
            'title': '', 'text': '保留输入', 'csrfmiddlewaretoken': token(),
        })
        self.assertContains(response, 'errorlist')
        self.assertContains(response, '保留输入')
        response = client.post(edit_url, {
            'title': '校园里的新发现', 'text': '修改后的校园手记。',
            'csrfmiddlewaretoken': token(),
        })
        self.assertRedirects(response, reverse('blogs:index'))
        self.assertRedirects(client.post(reverse('blogs:logout'), {
            'csrfmiddlewaretoken': token(),
        }), reverse('blogs:index'))
        self.assertContains(client.get(reverse('blogs:index')), '修改后的校园手记。')
        client.get(register_url)
        client.post(register_url, {
            'username': 'campus_reader', 'password1': password, 'password2': password,
            'csrfmiddlewaretoken': token(),
        })
        response = client.post(edit_url, {
            'title': '不能修改', 'text': '不能修改', 'csrfmiddlewaretoken': token(),
        })
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, '只能编辑自己的文章', status_code=403)
        post.refresh_from_db()
        self.assertEqual(post.text, '修改后的校园手记。')

    def test_all_mutating_forms_require_csrf_token(self):
        client = Client(enforce_csrf_checks=True)
        for name in ['register', 'login']:
            self.assertEqual(client.post(reverse('blogs:' + name), {}).status_code, 403)
        user = get_user_model().objects.create_user('csrf_author')
        post = BlogPost.objects.create(title='原始标题', text='原始正文', owner=user)
        client.force_login(user)
        for url in [reverse('blogs:new_post'), reverse('blogs:edit_post', args=[post.pk]),
                    reverse('blogs:logout')]:
            self.assertEqual(client.post(url, {'title': '篡改', 'text': '篡改'}).status_code, 403)
        post.refresh_from_db()
        self.assertEqual(post.title, '原始标题')
        self.assertEqual(BlogPost.objects.count(), 1)
