from django.db import migrations


def seed_tags(apps, schema_editor):
    tags = apps.get_model('blogs', 'Tag').objects.using(schema_editor.connection.alias)
    for name in ['课堂笔记', '校园日常', '阅读随笔', '活动见闻', '学习心得']:
        tags.get_or_create(name=name)


class Migration(migrations.Migration):
    dependencies = [('blogs', '0002_tag_blogpost_image_blogpost_image_alt_comment_and_more')]
    operations = [migrations.RunPython(seed_tags, migrations.RunPython.noop)]
