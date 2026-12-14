# SimpleFeedback

SimpleFeedback is a serverless feedback form for small websites. Visitors choose a category and enter a message, with the option to include their name. Site administrators can review submissions in DynamoDB through the AWS console.

## Architecture

```mermaid
flowchart TD
    Browser["Visitor browser"]
    Browser -->|"Load form over HTTPS"| CloudFront
    CloudFront -->|"Fetch static files"| S3["Private Amazon S3 bucket"]
    Browser -->|"POST /feedback"| API["Amazon API Gateway"]
    API --> Lambda["AWS Lambda"]
    Lambda --> DynamoDB["Amazon DynamoDB"]
```

CloudFront serves the static frontend from S3. The browser sends submissions to API Gateway, which invokes a Python Lambda function. Lambda validates the input and stores the feedback record in DynamoDB.

## Preview locally

1. Open `frontend/index.html` in a browser.
2. For preview mode, set `feedbackUrl` in that file to an empty string.
3. Choose a category, enter a message, and submit. Preview mode checks the form and shows a confirmation without sending a request.

## API

`POST /feedback` accepts a JSON body with `name`, `category`, and `message`. The `name` value can be an empty string. Choose a category value accepted by your deployment.

```json
{
  "name": "",
  "category": "<accepted-category>",
  "message": "It would help to have a search box on the home page."
}
```

| Response | Meaning |
|---|---|
| `201 Created` | The feedback was saved. The response body is `{"success": true, "message": "Feedback submitted."}`. |
| `400 Bad Request` | The submitted data failed validation. |

## Deploy on AWS

1. Set up the DynamoDB table and Python Lambda handler together. Match the table name and key schema to the handler configuration, and grant the Lambda execution role write access to the feedback table.
2. Configure API Gateway to invoke the Lambda function at `POST /feedback`.
3. Upload `frontend/index.html` to the root of a private S3 bucket. Serve it through CloudFront using Origin Access Control and set `index.html` as the default root object.
4. Configure API Gateway CORS to allow your CloudFront HTTPS origin, the `POST` method, and the `Content-Type` header.
5. Set `feedbackUrl` in your deployment copy of `frontend/index.html` to the full API Gateway endpoint, including `/feedback`. Upload the updated file to S3 and invalidate the relevant CloudFront paths if cached content still appears.

## Verify the deployment

1. Open the CloudFront URL and submit a recognizable test message using a valid category.
2. Confirm that the form shows a success message and that `POST /feedback` returns `201` in the browser’s Network tab.
3. Find the matching message in DynamoDB and confirm that its category and message were stored.

## Teardown

Save any data and logs you need before deleting the deployment. Remove the project’s CloudFront distribution, S3 bucket and objects, API Gateway API, Lambda function, and DynamoDB table. Remove IAM resources and CloudWatch log groups created solely for this deployment.
