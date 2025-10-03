from django.db import models
from datetime import datetime
from django.contrib.auth.models import User

# Create your models here.
# class SoftDelete():
#     def delete():     
    

class author(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE,null=True,blank=True)
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        # If there’s no user linked, create one automatically
        if not self.user:
            username = self.name.lower().replace(" ", "_")
            password = '1234'  # random password
            user = User.objects.create_user(username=username, password=password)
            self.user = user
        super().save(*args, **kwargs)
        
        
    
class Blog(models.Model):
    STATUS_CHOICE = [
        ("draft", "Draft"),
        ("published", "Published"),
        ]
    title = models.CharField(max_length=200)
    body = models.CharField(max_length= 1000)
    author = models.ForeignKey(
        author,                # 👈 Reference the Author model
        on_delete=models.SET_NULL,null=True,blank=True,default='unassigned',
        related_name="blog_posts"
    )
    status = models.CharField(choices=STATUS_CHOICE,default='draft',max_length=10, )
    timestamp = models.DateTimeField(default=datetime.now)
    # created_at = models.DateTimeField(auto_now_add=True,default=datetime.now)  # set once
    # updated_at = models.DateTimeField(auto_now=True)      # update every save

    def __str__(self):
        return self.title

