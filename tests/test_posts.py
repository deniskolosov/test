# TODO: Implement Post tests
#
# Required tests:
#
# 1. test_create_post(client)
#    - Create a user first
#    - Create a post with that user as author
#    - Assert status code 201
#    - Assert post has correct title, content, author_id
#    - Assert post has id and timestamps
#
# 2. test_create_post_invalid_author(client)
#    - Try to create post with non-existent author_id
#    - Assert status code 404 or 400
#
# 3. test_read_posts(client)
#    - Create user and multiple posts
#    - Get list of posts
#    - Assert status code 200
#    - Assert returns list with correct number of posts
#
# 4. test_read_post(client)
#    - Create user and post
#    - Get single post by id
#    - Assert status code 200
#    - Assert post has author information (nested)
#
# 5. test_read_post_not_found(client)
#    - Try to get non-existent post
#    - Assert status code 404
#
# 6. test_update_post(client)
#    - Create user and post
#    - Update post title/content
#    - Assert status code 200
#    - Assert changes are reflected
#
# 7. test_update_post_not_found(client)
#    - Try to update non-existent post
#    - Assert status code 404
#
# 8. test_delete_post(client)
#    - Create user and post
#    - Delete post
#    - Assert status code 204
#    - Verify post is deleted (404 on GET)
#
# 9. test_delete_post_not_found(client)
#    - Try to delete non-existent post
#    - Assert status code 404
#
# 10. test_get_user_posts(client)
#     - Create user and multiple posts
#     - Get posts by user_id
#     - Assert returns only that user's posts
#
# 11. test_post_crud_flow(client)
#     - Complete CRUD flow: CREATE -> READ -> UPDATE -> DELETE
#     - Similar to test_user_crud_flow
#
# Example structure:
#
# def test_create_post(client):
#     # Create user first
#     user_response = client.post(
#         "/users/",
#         json={"email": "author@example.com", "username": "author"}
#     )
#     user_id = user_response.json()["id"]
#
#     # Create post
#     response = client.post(
#         "/posts/",
#         json={
#             "title": "Test Post",
#             "content": "Test content",
#             "author_id": user_id
#         }
#     )
#     assert response.status_code == 201
#     # YOUR ASSERTIONS HERE
#
# Continue with other tests...
