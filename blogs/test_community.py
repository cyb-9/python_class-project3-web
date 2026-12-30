from io import BytesIO

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase
from django.urls import reverse
from PIL import Image

from .models import BlogPost, Comment, Favorite, Like, Profile, Tag


class CommunityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model()
        cls.author = users.objects.create_user('campus_author')
        cls.reader = users.objects.create_user('campus_reader')
        cls.tag = Tag.objects.get(name='校园日常')
        cls.post = BlogPost.objects.create(
            title='雨天散步', text='图书馆门前的银杏。' * 30, owner=cls.author,
        )
        cls.post.tags.add(cls.tag)
        cls.other_post = BlogPost.objects.create(
            title='另一篇记录', text='同样提到了银杏。', owner=cls.reader,
        )

    def post_url(self, name, *args):
        return reverse(f'blogs:{name}', args=[self.post.pk, *args])

    def test_public_article_preserves_full_text_and_stable_share_link(self):
        response = self.client.get(self.post_url('post_detail'), {'utm': 'example'})
        self.assertContains(response, self.post.text)
        self.assertEqual(response.context['share_url'], 'http://testserver' + self.post_url('post_detail'))
        self.assertNotContains(self.client.get(reverse('blogs:index')), self.post.text)

    def test_searches_title_text_author_and_combines_tag(self):
        for query, expected in [
            ({'q': '雨天'}, [self.post]),
            ({'q': '银杏'}, [self.post, self.other_post]),
            ({'q': 'CAMPUS_AUTHOR'}, [self.post]),
            ({'q': '银杏', 'tag': self.tag.pk}, [self.post]),
            ({'q': '不存在', 'tag': self.tag.pk}, []),
        ]:
            with self.subTest(query=query):
                response = self.client.get(reverse('blogs:index'), query)
                self.assertEqual(list(response.context['posts']), expected)

    def test_like_actions_and_independent_public_counts(self):
        like = self.post_url('update_like')
        self.assertEqual(self.client.post(like, {'action': 'add'}).status_code, 302)
        self.client.force_login(self.reader)
        self.assertEqual(self.client.get(like).status_code, 405)
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.reader)
        self.assertEqual(csrf_client.post(like, {'action': 'add'}).status_code, 403)

        for _ in range(2):
            self.client.post(like, {'action': 'add'})
        self.assertEqual(Like.objects.filter(post=self.post).count(), 1)
        Like.objects.create(post=self.post, user=self.author)
        Favorite.objects.create(post=self.post, user=self.reader)
        for text in ['校园故事', '期待续篇', '雨天要带伞']:
            Comment.objects.create(post=self.post, author=self.reader, text=text)
        response = self.client.get(reverse('blogs:index'), {'tag': self.tag.pk})
        post, = response.context['posts']
        self.assertEqual((post.like_count, post.favorite_count, post.comment_count), (2, 1, 3))
        self.assertTrue(post.liked)
        self.assertContains(response, 'aria-pressed="true"')

        response = self.client.post(like, {'action': 'remove', 'source': 'index', 'tag': self.tag.pk})
        self.assertEqual(response.url, f'/?tag={self.tag.pk}#post-{self.post.pk}')
        self.assertEqual(list(Like.objects.filter(post=self.post).values_list('user', flat=True)), [self.author.pk])

    def test_profile_nickname_and_avatar_are_public_and_scoped_to_owner(self):
        url = reverse('blogs:profile')
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.author)
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertFalse(Profile.objects.exists())
        storage = {**settings.STORAGES, 'default': {
            'BACKEND': 'django.core.files.storage.InMemoryStorage',
        }}
        with self.settings(STORAGES=storage):
            invalid = self.client.post(url, {'nickname': '字' * 41})
            self.assertIn('nickname', invalid.context['form'].errors)
            response = self.client.post(url, {
                'nickname': '银杏同学', 'avatar': self.make_image(), 'user': self.reader.pk,
            })
            self.assertRedirects(response, url)
            profile = Profile.objects.get(user=self.author)
            self.assertFalse(Profile.objects.filter(user=self.reader).exists())
            self.client.logout()
            home = self.client.get(reverse('blogs:index'), {'q': '银杏同学'})
            self.assertEqual(list(home.context['posts']), [self.post])
            self.assertContains(home, '银杏同学')
            self.assertContains(home, profile.avatar.url)
            with profile.avatar.open('rb') as stored, Image.open(stored) as decoded:
                self.assertEqual(decoded.size, (512, 256))

    def test_password_requires_current_password_and_keeps_session(self):
        current = 'Campus-old-pass!328'
        updated = 'Different-pass!627'
        self.author.set_password(current)
        self.author.save()
        self.client.force_login(self.author)
        url = reverse('blogs:password_change')
        fields = {'new_password1': updated, 'new_password2': updated}
        response = self.client.post(url, {**fields, 'old_password': 'incorrect'})
        self.assertIn('old_password', response.context['form'].errors)
        self.author.refresh_from_db()
        self.assertTrue(self.author.check_password(current))
        self.assertRedirects(
            self.client.post(url, {**fields, 'old_password': current}),
            reverse('blogs:profile'),
        )
        self.author.refresh_from_db()
        self.assertTrue(self.author.check_password(updated))
        self.assertEqual(int(self.client.session['_auth_user_id']), self.author.pk)

    def test_personal_collections_and_idempotent_favorites(self):
        mine = reverse('blogs:my_posts')
        favorites = reverse('blogs:favorites')
        update = self.post_url('update_favorite')
        for url in [mine, favorites]:
            self.assertEqual(self.client.get(url).status_code, 302)
        self.assertEqual(self.client.post(update).status_code, 302)
        self.client.force_login(self.reader)
        self.assertEqual(list(self.client.get(mine).context['posts']), [self.other_post])
        self.assertEqual(self.client.get(update).status_code, 405)
        for _ in range(2):
            self.assertRedirects(self.client.post(update, {'action': 'add'}), self.post_url('post_detail'))
        self.assertEqual(Favorite.objects.count(), 1)
        self.assertEqual(list(self.client.get(favorites).context['posts']), [self.post])
        self.client.force_login(self.author)
        self.assertEqual(list(self.client.get(favorites).context['posts']), [])
        self.client.post(update, {'action': 'remove'})
        self.assertTrue(Favorite.objects.filter(post=self.post, user=self.reader).exists())
        self.client.force_login(self.reader)
        self.assertRedirects(self.client.post(update, {'action': 'remove', 'source': 'collection'}), favorites)
        self.assertFalse(Favorite.objects.exists())

    def test_comments_are_public_and_only_comment_author_can_delete(self):
        add = self.post_url('add_comment')
        self.assertEqual(self.client.post(add, {'text': '匿名评论'}).status_code, 302)
        self.client.force_login(self.reader)
        for text in ['  ', '字' * 501]:
            self.assertEqual(self.client.post(add, {'text': text}).status_code, 400)
        self.client.post(add, {'text': '<b>校园回忆</b>', 'author': self.author.pk})
        comment = Comment.objects.get()
        self.assertEqual(comment.author, self.reader)
        delete = self.post_url('delete_comment', comment.pk)
        self.client.logout()
        self.assertContains(self.client.get(self.post_url('post_detail')), '&lt;b&gt;校园回忆&lt;/b&gt;')
        self.client.force_login(self.author)
        self.assertEqual(self.client.post(delete).status_code, 403)
        self.client.force_login(self.reader)
        self.assertEqual(self.client.get(delete).status_code, 405)
        wrong_post = reverse('blogs:delete_comment', args=[self.other_post.pk, comment.pk])
        self.assertEqual(self.client.post(wrong_post).status_code, 404)
        self.assertTrue(Comment.objects.filter(pk=comment.pk).exists())
        self.assertEqual(self.client.post(delete).status_code, 302)
        self.assertFalse(Comment.objects.exists())

    def test_image_upload_replace_and_clear_with_tags(self):
        self.client.force_login(self.author)
        storage = {**settings.STORAGES, 'default': {
            'BACKEND': 'django.core.files.storage.InMemoryStorage',
        }}
        with self.settings(STORAGES=storage):
            data = {'title': '校园照片', 'text': '雨后的校园。', 'tags': [self.tag.pk]}
            create = reverse('blogs:new_post')
            invalid = self.client.post(create, {
                **data, 'image': SimpleUploadedFile('bad.png', b'not an image'),
                'image_alt': '校园',
            })
            self.assertIn('image', invalid.context['form'].errors)
            missing_alt = self.client.post(create, {**data, 'image': self.make_image()})
            self.assertIn('image_alt', missing_alt.context['form'].errors)
            self.assertFalse(BlogPost.objects.filter(title=data['title']).exists())

            response = self.client.post(create, {
                **data, 'image': self.make_image(), 'image_alt': '雨后的校园小路',
            })
            self.assertRedirects(response, reverse('blogs:index'))
            post = BlogPost.objects.get(title=data['title'])
            self.assertEqual(list(post.tags.all()), [self.tag])
            self.assertTrue(post.image.name.endswith('.webp'))
            with post.image.open('rb') as stored, Image.open(stored) as decoded:
                self.assertEqual(decoded.format, 'WEBP')
                self.assertEqual(decoded.size, (1800, 900))
            detail = reverse('blogs:post_detail', args=[post.pk])
            self.assertContains(self.client.get(detail), 'alt="雨后的校园小路"')

            edit = reverse('blogs:edit_post', args=[post.pk])
            original_image = post.image.name
            self.client.post(edit, {**data, 'image_alt': '保留原图'})
            post.refresh_from_db()
            self.assertEqual(post.image.name, original_image)
            self.client.post(edit, {**data, 'image': self.make_image(), 'image_alt': '新的配图'})
            post.refresh_from_db()
            self.assertNotEqual(post.image.name, original_image)
            self.client.post(edit, {**data, 'image-clear': 'on', 'image_alt': '新的配图'})
            post.refresh_from_db()
            self.assertFalse(post.image)
            self.assertEqual(post.image_alt, '')

    @staticmethod
    def make_image():
        payload = BytesIO()
        Image.new('RGB', (2000, 1000), 'green').save(payload, format='PNG')
        return SimpleUploadedFile('campus.png', payload.getvalue(), content_type='image/png')
