from django.shortcuts import render

# Create your views here.
from django.db.models import Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import Blog
from .serializers import BlogSerializer



# List + Create
@api_view(["GET", "POST"])
@permission_classes([permissions.IsAuthenticatedOrReadOnly])
def post_list_create(request):
    if request.method == "GET":
        user = request.user
        if not user.is_authenticated:
            posts = Blog.objects.filter(status="published")
        else:
            posts = Blog.objects.filter(Q(status="published") | Q(author=user.author))
        serializer = BlogSerializer(posts, many=True)
        return Response(serializer.data)

    elif request.method == "POST":
        serializer = BlogSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(author=request.user.author)  # link logged-in user
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# Retrieve + Update + Delete
@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([permissions.IsAuthenticatedOrReadOnly])
def post_detail(request, pk):
    try:
        post = Blog.objects.get(pk=pk)
    except Blog.DoesNotExist:
        return Response({"error": "Post not found"}, status=status.HTTP_404_NOT_FOUND)

    # GET
    if request.method == "GET":
        if post.status == "draft" and (not request.user.is_authenticated or post.author != request.user.author):
            return Response({"error": "You do not have permission to view this draft."}, status=status.HTTP_403_FORBIDDEN)
        serializer = BlogSerializer(post)
        return Response(serializer.data)

    # UPDATE
    elif request.method in ["PUT", "PATCH"]:
        if post.author != request.user.author:
            return Response({"error": "You can only edit your own posts."}, status=status.HTTP_403_FORBIDDEN)
        serializer = BlogSerializer(post, data=request.data, partial=(request.method == "PATCH"))
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # DELETE
    elif request.method == "DELETE":
        if post.author != request.user.author:
            return Response({"error": "You can only delete your own posts."}, status=status.HTTP_403_FORBIDDEN)
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
