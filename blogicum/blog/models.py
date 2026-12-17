from django.db import models
from django.contrib.auth import get_user_model
from core.models import CreatedModel, PublishedModel


User = get_user_model()


class Category(CreatedModel, PublishedModel):
    title = models.CharField(max_length=256,
                             verbose_name="Заголовок")
    description = models.TextField(verbose_name="Описание")
    slug = models.SlugField(
        unique=True,
        verbose_name="Идентификатор",
        help_text=(
            'Идентификатор страницы для URL; '
            'разрешены символы латиницы, цифры, дефис и подчёркивание.')
    )

    class Meta:
        verbose_name = "категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.title


class Location(CreatedModel, PublishedModel):
    name = models.CharField(max_length=256,
                            verbose_name="Название места")

    class Meta:
        verbose_name = "местоположение"
        verbose_name_plural = "Местоположения"

    def __str__(self):
        return self.name


class Post(CreatedModel, PublishedModel):
    title = models.CharField(max_length=256,
                             verbose_name="Заголовок")
    text = models.TextField(verbose_name="Текст")
    pub_date = models.DateTimeField(
        verbose_name="Дата и время публикации",
        help_text=(
            'Если установить дату и время в будущем — '
            'можно делать отложенные публикации.')
    )
    image = models.ImageField("Изображение",
                              upload_to="post_images/",
                              blank=True)
    author = models.ForeignKey(to=User,
                               on_delete=models.CASCADE,
                               related_name="posts",
                               verbose_name="Автор публикации")
    location = models.ForeignKey(to=Location,
                                 on_delete=models.SET_NULL,
                                 blank=True,
                                 null=True,
                                 related_name="posts",
                                 verbose_name="Местоположение")
    category = models.ForeignKey(to=Category,
                                 on_delete=models.SET_NULL,
                                 null=True,
                                 related_name="posts",
                                 verbose_name="Категория")

    class Meta:
        verbose_name = "публикация"
        verbose_name_plural = "Публикации"

    def __str__(self):
        return self.title


class Comment(CreatedModel):
    text = models.TextField("Текст комментария")
    post = models.ForeignKey(
        Post,
        models.CASCADE,
        related_name="comments",
        verbose_name="Публикация"
    )
    author = models.ForeignKey(
        User,
        models.CASCADE,
        related_name="comments",
        verbose_name="Автор"
    )

    class Meta:
        verbose_name = "комментарий"
        verbose_name_plural = "Комментарии"
        ordering = ["created_at"]

    def __str__(self):
        return f'Комментарий от {self.author.username} к {self.post.title}'
