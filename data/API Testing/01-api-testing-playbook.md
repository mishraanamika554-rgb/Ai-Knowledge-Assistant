Introduction to API Testing
API Testing is a type of software testing used to verify whether an Application Programming Interface (API) works correctly. It checks whether two software applications communicate properly, whether the API returns accurate responses, whether data is transferred correctly, and whether the system handles errors appropriately.
API testing mainly focuses on the backend functionality of an application rather than its user interface.
Example: Consider a childcare management application like KidCare. When a parent logs in, the application sends a login request to the backend API. The API verifies the credentials and returns a response indicating whether the login was successful or unsuccessful.
API testing checks whether this entire communication works as expected.
1. What is API Testing?
Answer:
API Testing is a software testing technique used to validate the functionality, reliability, performance, security, and correctness of APIs.
An API acts as a bridge between two software components, allowing them to exchange information. API testing verifies that requests sent to the API are processed correctly and that the API returns the expected responses.
During API testing, testers check:
•	Whether the API is accessible.
•	Whether the correct data is returned.
•	Whether HTTP status codes are correct.
•	Whether request parameters and headers work properly.
•	Whether the API handles invalid inputs.
•	Whether authentication and authorization are working.
•	Whether the API responds within an acceptable time.
Example:
In KidCare, a parent enters their email address and password to log in.
The application sends the following request:
POST /api/login
Request body:
{
  "email": "parent@gmail.com",
  "password": "password123"
}
Expected response:
{
  "message": "Login successful",
  "status": true,
  "user_id": 101
}
API testing verifies that the login API returns the correct response when valid credentials are provided.
2. What is an API, and why is it used?
Answer:
API stands for Application Programming Interface. It is a set of rules and protocols that allows different software applications or components to communicate with each other.
APIs help applications exchange data without requiring them to know the internal implementation of each other.
Why are APIs used?
1.	Communication: APIs allow frontend and backend systems to communicate.
2.	Data Exchange: They help transfer information between applications.
3.	Integration: APIs connect third-party services with existing applications.
4.	Automation: They allow applications to perform operations automatically.
5.	Reusability: The same API can be used by multiple applications.
Example:
In KidCare:
•	The parent uses the mobile application.
•	The application sends a request to the backend API.
•	The backend communicates with the database.
•	The API returns the requested information.
•	The mobile application displays the information to the parent.
This communication takes place through APIs.
3. What are the different types of APIs?
Answer:
APIs can be classified based on their accessibility and how they communicate.
A. Based on accessibility
1. Public APIs
Public APIs are available for external developers and applications to use. They may require an API key or subscription.
Example: A weather application using a public weather API to retrieve temperature information.
2. Private APIs
Private APIs are designed for internal use within an organization. They are generally not accessible to the public.
Example: A company's internal employee management API.
3. Partner APIs
Partner APIs are shared with specific business partners to support integrations.
Example: A payment gateway API integrated with an e-commerce website.
4. Composite APIs
Composite APIs combine multiple API requests into a single request to retrieve information from different services.
Example: An application retrieving user details, order history, and payment information through one combined operation.
B. Based on communication style
•	REST API
•	SOAP API
•	GraphQL API
•	WebSocket API
•	RPC API
Each type has different communication methods and use cases.
4. What is REST API Testing?
Answer:
REST stands for Representational State Transfer. REST API testing is the process of testing APIs that follow REST architectural principles.
REST APIs commonly use HTTP methods to perform operations on resources.
The most commonly used HTTP methods are:
HTTP Method	Purpose	Example
GET	Retrieve data	Get parent details
POST	Create new data	Register a parent
PUT	Update an entire resource	Update parent profile
PATCH	Partially update data	Update phone number
DELETE	Delete a resource	Delete a parent account
Example:
Suppose KidCare provides the following API endpoints:
GET /api/parents
POST /api/parents
PUT /api/parents/101
DELETE /api/parents/101
A tester verifies whether:
•	GET retrieves parent details.
•	POST creates a new parent.
•	PUT updates the parent information.
•	DELETE removes the parent record.
REST APIs generally exchange data in JSON format.
5. What is the difference between GET and POST methods?
Answer:
GET and POST are two commonly used HTTP methods in API testing.
GET Method:
GET is used to retrieve information from a server. It should not modify the server's data.
Example:
GET /api/parents/101
Expected response:
{
  "id": 101,
  "name": "Anamika",
  "email": "anamika@gmail.com"
}
POST Method:
POST is used to submit data to the server, commonly to create a new resource.
Example:
POST /api/parents
Request body:
{
  "name": "Anamika",
  "email": "anamika@gmail.com"
}
Expected response:
{
  "message": "Parent registered successfully",
  "id": 102
}
Key differences:
GET	POST
Retrieves information	Submits information
Usually does not modify data	Often creates or processes data
Parameters can appear in the URL	Data is commonly sent in the request body
Generally safe and idempotent	Not necessarily idempotent
Can be cached	Usually not cached by default
6. What are HTTP Status Codes in API Testing?
Answer:
HTTP status codes are three-digit numbers returned by a server to indicate the result of an API request.
They help testers understand whether a request was successful, whether an error occurred, or whether additional action is required.
There are five major categories:
Status Code	Meaning	Explanation
200	OK	Request completed successfully
201	Created	New resource successfully created
204	No Content	Request successful, but no response body
400	Bad Request	Invalid request sent by the client
401	Unauthorized	Authentication is missing or invalid
403	Forbidden	User does not have permission
404	Not Found	Requested resource does not exist
405	Method Not Allowed	HTTP method is not supported
409	Conflict	Request conflicts with existing data
415	Unsupported Media Type	Unsupported request content type
422	Unprocessable Content	Request data cannot be processed
429	Too Many Requests	Too many requests sent
500	Internal Server Error	Unexpected server-side error
502	Bad Gateway	Invalid response from an upstream server
503	Service Unavailable	Server is temporarily unavailable
504	Gateway Timeout	Upstream server did not respond in time
Example:
If a parent requests information about a child whose ID does not exist:
GET /api/children/999
Expected response:
{
  "error": "Child not found"
}
Expected status code: 404 Not Found.
A tester verifies whether the actual status code matches the expected status code.
7. What is the difference between Authentication and Authorization?
Answer:
Authentication and Authorization are two important security concepts in API testing.
Authentication:
Authentication verifies the identity of a user. It answers the question: "Who are you?"
Example: A parent enters their email address and password to log in to KidCare.
The system verifies the credentials before allowing access.
Authorization:
Authorization determines what an authenticated user is allowed to access or perform. It answers the question: "What are you allowed to do?"
Example:
•	A parent can view their child's information.
•	A teacher can update attendance.
•	An administrator can manage users and application settings.
Difference:
Authentication	Authorization
Verifies user identity	Checks user permissions
Happens before authorization	Happens after authentication
Uses passwords, tokens, etc.	Uses roles and permissions
Answers who you are	Answers what you can access
API Testing Example:
A tester checks:
1.	Whether login works with valid credentials.
2.	Whether invalid credentials return an appropriate error.
3.	Whether a valid authentication token is accepted.
4.	Whether a parent is prevented from accessing administrator-only APIs.
8. What is JSON, and why is it used in API Testing?
Answer:
JSON stands for JavaScript Object Notation. It is a lightweight data format used to exchange information between applications.
JSON is commonly used in REST APIs because it is easy to read, write, and process.
JSON stores information in key-value pairs.
Example:
{
  "id": 101,
  "name": "Anamika",
  "email": "anamika@gmail.com",
  "age": 22,
  "active": true
}
In this example:
•	id is a key and 101 is its value.
•	name is a key and Anamika is its value.
•	active is a Boolean value.
Why is JSON used?
•	It is lightweight.
•	It is easy to understand.
•	It supports different data types.
•	It is supported by most programming languages.
•	It allows structured data exchange.
In API Testing:
A tester checks whether:
•	JSON syntax is valid.
•	Required keys are present.
•	Values have the correct data types.
•	The response contains the expected information.
•	Null and missing values are handled properly.
9. What is Postman, and how is it used for API Testing?
Answer:
Postman is a popular API development and testing tool that allows testers and developers to send API requests and examine server responses.
It provides an easy graphical interface for testing APIs without writing large amounts of code.
Important features of Postman:
1.	Request Creation: Create GET, POST, PUT, PATCH, and DELETE requests.
2.	Headers: Add authentication tokens and content types.
3.	Request Body: Send JSON or other data formats.
4.	Response Validation: Check status codes, response bodies, and headers.
5.	Collections: Organize multiple API requests.
6.	Automated Testing: Write JavaScript test scripts.
7.	Environment Variables: Store reusable values such as base URLs and tokens.
Example of API Testing using Postman:
Step 1: Open Postman.
Step 2: Create a new HTTP request.
Step 3: Select GET as the request method.
Step 4: Enter the API endpoint:
https://jsonplaceholder.typicode.com/users
Step 5: Click Send.
Step 6: Examine the response.
Step 7: Verify the status code, response time, and returned JSON data.
If the API returns the expected information with status code 200, the test passes for that particular scenario.
10. What is the difference between API Testing and UI Testing?
Answer:
API Testing and UI Testing are two important types of software testing, but they focus on different parts of an application.
API Testing:
API testing verifies the communication between software components. It checks backend functionality, data exchange, business logic, and server responses.
UI Testing:
UI stands for User Interface. UI testing verifies the visual elements and functionality of an application that users interact with.
Example:
Consider the KidCare application login page.
API Testing checks:
•	Whether the login endpoint works.
•	Whether valid credentials are accepted.
•	Whether invalid credentials are rejected.
•	Whether the correct authentication token is generated.
UI Testing checks:
•	Whether the email field is visible.
•	Whether the password field works.
•	Whether the login button is clickable.
•	Whether error messages are displayed properly.
API Testing	UI Testing
Tests backend functionality	Tests frontend functionality
Focuses on requests and responses	Focuses on visual elements
Can be performed using Postman	Can be performed using Selenium or Playwright
Usually faster	Often slower
Does not require a graphical interface	Requires interaction with the UI
Both types of testing are important for ensuring application quality.
11. What are the different types of API Testing?
Answer:
There are several types of API testing, and each focuses on a different aspect of API quality.
1. Functional Testing
Checks whether the API performs its intended functionality.
Example: Verifying whether the login API accepts valid credentials.
2. Integration Testing
Checks whether different services or components communicate correctly.
Example: Verifying whether the registration API successfully saves parent information in the database.
3. Performance Testing
Checks how efficiently an API responds under different workloads.
Example: Measuring how long the user details API takes to respond.
4. Load Testing
Checks how the API performs under expected or normal high traffic.
Example: Testing whether an API can handle 1,000 concurrent users.
5. Stress Testing
Checks how an API behaves beyond its expected capacity.
Example: Increasing requests beyond the supported limit to identify when performance starts degrading.
6. Security Testing
Identifies security vulnerabilities and checks whether unauthorized users can access protected information.
Example: Checking whether a parent can access another parent's private information.
7. Negative Testing
Checks how the API behaves when invalid or unexpected data is provided.
Example: Sending an empty email address during registration.
8. Regression Testing
Ensures that new changes do not break existing API functionality.
Example: After modifying the login API, checking whether registration and profile APIs still work correctly.
9. Contract Testing
Verifies whether an API follows its agreed request and response structure.
Example: Checking whether the API returns the expected fields and data types defined in its API contract.
10. Compatibility Testing
Checks whether an API works correctly with different systems, clients, or supported versions.
12. What is API Endpoint?
Answer:
An API endpoint is a specific URL through which an application accesses a particular resource or performs an operation.
An endpoint represents the location where an API can receive requests.
Example:
Consider the following KidCare API endpoints:
GET /api/children
GET /api/children/101
POST /api/children
PUT /api/children/101
DELETE /api/children/101
Explanation:
•	/api/children retrieves all children.
•	/api/children/101 retrieves information about child ID 101.
•	POST /api/children creates a new child record.
•	PUT /api/children/101 updates child information.
•	DELETE /api/children/101 deletes the child record.
Components of an API URL:
Example:
https://example.com/api/children/101
•	https – Protocol.
•	example.com – Domain.
•	/api/children/101 – API path or endpoint.
Testers use endpoints to send requests and validate API functionality.
13. What are API Headers, Parameters, and Request Body?
Answer:
Headers, parameters, and request bodies are important parts of an API request. They provide the information required by the server to process a request.
A. Headers
Headers provide additional information about an API request or response.
Example:
Content-Type: application/json
Authorization: Bearer your_access_token
•	Content-Type specifies the format of the request body.
•	Authorization provides authentication credentials.
B. Parameters
Parameters are values passed to an API to specify or filter the requested information.
Common types include:
1. Path Parameters
Used to identify a specific resource.
Example:
GET /api/children/101
Here, 101 is the path parameter.
2. Query Parameters
Used to filter, sort, or control the returned information.
Example:
GET /api/children?age=5&status=active
Here:
•	age=5
•	status=active
are query parameters.
C. Request Body
The request body contains the data sent to the server, commonly in POST, PUT, or PATCH requests.
Example:
{
  "name": "Anamika",
  "age": 22,
  "email": "anamika@gmail.com"
}
In API Testing:
A tester verifies whether the API correctly processes headers, parameters, and request body data.
14. What is API Response Validation?
Answer:
API Response Validation is the process of checking whether the response received from an API matches the expected result.
It ensures that the API returns accurate and complete information.
Important things to validate:
1.	Status Code: Check whether the correct HTTP status code is returned.
2.	Response Body: Verify that the returned data is correct.
3.	Response Headers: Check content type and other relevant headers.
4.	Response Time: Ensure that the API responds within the expected time.
5.	Data Types: Verify that values have the correct data types.
6.	Required Fields: Check whether all mandatory fields are present.
7.	Error Messages: Verify whether meaningful error messages are returned.
Example:
Suppose a tester sends:
GET /api/parents/101
Expected response:
{
  "id": 101,
  "name": "Anamika",
  "email": "anamika@gmail.com"
}
The tester validates:
•	Status code is 200.
•	ID is 101.
•	Name is Anamika.
•	Email is correct.
•	All expected fields are present.
•	Response time is acceptable.
If all expected conditions are satisfied, the test case passes.
15. What is Negative Testing in API Testing?
Answer:
Negative Testing is a testing technique in which testers provide invalid, incomplete, unexpected, or incorrect inputs to verify whether an API handles errors properly.
It ensures that the API does not crash or produce incorrect results when users provide invalid data.
Examples of Negative Testing:
Consider a KidCare registration API.
Scenario 1: Empty Email
Request:
{
  "email": "",
  "password": "password123"
}
Expected result: The API should return a validation error.
Scenario 2: Invalid Email Format
Request:
{
  "email": "anamika123",
  "password": "password123"
}
Expected result: The API should reject the invalid email format.
Scenario 3: Missing Password
Request:
{
  "email": "anamika@gmail.com"
}
Expected result: The API should indicate that the password is required.
Scenario 4: Invalid Resource ID
Request:
GET /api/children/99999
Expected result: The API should return 404 if the child does not exist.
Importance of Negative Testing:
•	Identifies validation issues.
•	Prevents unexpected application failures.
•	Improves application security.
•	Ensures proper error handling.
•	Improves overall application reliability.
16. What is Authentication Token in API Testing?
Answer:
An authentication token is a digital credential used to verify a user's identity and allow access to protected API resources.
Many modern APIs use token-based authentication instead of sending the username and password with every request.
One common token format is JWT (JSON Web Token).
How token-based authentication works:
1.	The user enters login credentials.
2.	The application sends the credentials to the login API.
3.	The server validates the credentials.
4.	If valid, the server generates an authentication token.
5.	The application stores the token securely.
6.	The token is sent with subsequent protected API requests.
7.	The server validates the token before allowing access.
Example:
Request:
GET /api/profile
Header:
Authorization: Bearer eyJhbGciOiJIUzI1NiJ9...
Expected response:
{
  "id": 101,
  "name": "Anamika",
  "message": "Profile retrieved successfully"
}
What should testers verify?
•	Valid tokens allow authorized access.
•	Invalid tokens are rejected.
•	Expired tokens are rejected.
•	Missing tokens return an authentication error.
•	Users cannot access resources beyond their permissions.
17. What is the difference between PUT and PATCH methods?
Answer:
PUT and PATCH are HTTP methods used to update existing resources.
However, they differ in how they handle updates.
PUT Method:
PUT is generally used to replace the complete representation of an existing resource.
Example:
Existing parent information:
{
  "name": "Anamika",
  "email": "anamika@gmail.com",
  "phone": "9876543210"
}
PUT request:
{
  "name": "Anamika Mishra",
  "email": "anamika@gmail.com",
  "phone": "9123456780"
}
The complete resource representation is provided.
PATCH Method:
PATCH is used to update only specific fields of a resource.
Example:
PATCH /api/parents/101
Request body:
{
  "phone": "9123456780"
}
Only the phone number is updated.
Difference:
PUT	PATCH
Generally replaces the complete resource	Updates selected fields
Usually requires the complete representation	Requires only changed fields
Idempotent	Not necessarily idempotent
Used for full updates	Used for partial updates
During API testing, testers should verify whether the correct fields are updated and whether unchanged fields remain unaffected.
18. What is Idempotency in API Testing?
Answer:
Idempotency is a property of an API operation in which making the same request multiple times produces the same intended effect on the server as making it once.
It is important for preventing duplicate operations when requests are accidentally repeated.
Example:
Suppose a tester sends the following request:
DELETE /api/children/101
The first request deletes child ID 101.
If the same DELETE request is sent again, it should not delete any additional resource or create an unintended change.
Both requests should result in the same final server state.
Common HTTP methods:
HTTP Method	Idempotent?
GET	Yes
PUT	Yes
DELETE	Yes
HEAD	Yes
OPTIONS	Yes
POST	Not necessarily
PATCH	Not necessarily
Why is idempotency important?
•	Prevents duplicate processing.
•	Improves API reliability.
•	Helps handle network failures.
•	Prevents accidental repeated operations.
•	Is especially important in payment and transaction systems.
For example, a payment API may use an idempotency key to ensure that retrying a payment request does not charge the customer twice.
19. What is API Automation Testing?
Answer:
API Automation Testing is the process of using scripts and automation tools to execute API test cases automatically instead of manually testing each request.
It helps testers validate APIs quickly and repeatedly.
Popular API Automation Testing Tools:
•	Postman
•	REST Assured
•	Pytest with Requests
•	SoapUI
•	Karate
•	Playwright API testing
Example using Python:
The Python Requests library can be used to send HTTP requests and validate API responses.
First, install the library:
pip install requests
Python code:
import requestsurl = "https://jsonplaceholder.typicode.com/users"response = requests.get(url)# Check status codeassert response.status_code == 200# Convert response into JSONdata = response.json()# Check whether data existsassert len(data) > 0# Print the resultprint("API Test Passed")print(data[0])
Explanation:
1.	requests.get(url) sends a GET request.
2.	response.status_code checks the HTTP status code.
3.	response.json() converts the JSON response into Python data.
4.	assert validates the expected conditions.
5.	If all assertions pass, the test completes successfully.
Benefits of API Automation Testing:
•	Saves time.
•	Reduces repetitive manual work.
•	Improves test coverage.
•	Supports regression testing.
•	Helps identify defects early.
•	Can be integrated into CI/CD pipelines.
20. What are the common challenges in API Testing, and how can they be resolved?
Answer:
API testing can involve several challenges because APIs communicate with different systems, databases, and external services.
Some common challenges include:
1. Authentication Issues
Problem: Testers may face difficulties accessing protected APIs because of missing, invalid, or expired tokens.
Solution: Use valid authentication credentials and verify token generation, expiration, and authorization rules.
2. Incomplete API Documentation
Problem: Sometimes API documentation does not contain sufficient information about endpoints, parameters, or expected responses.
Solution: Ask developers for updated API specifications, such as Swagger or OpenAPI documentation.
3. Incorrect Test Data
Problem: Invalid or duplicate test data can cause unexpected test failures.
Solution: Prepare proper test data and maintain separate test environments.
4. Environment Issues
Problem: APIs may behave differently in development, testing, and production environments.
Solution: Use separate environment configurations and validate environment-specific settings.
5. Dependency on Other Services
Problem: An API may depend on databases or external services that are unavailable during testing.
Solution: Use mock services or test environments to simulate external dependencies.
6. Performance Issues
Problem: API response times may increase when many users send requests simultaneously.
Solution: Perform load and stress testing using suitable performance testing tools.
7. Security Vulnerabilities
Problem: APIs may expose sensitive information or allow unauthorized access.
Solution: Perform security testing, validate authentication and authorization, and follow secure API development practices.
8. Complex Response Validation
Problem: APIs may return large JSON responses containing nested objects and arrays.
Solution: Use automated assertions and JSON schema validation to verify response structure and data types.
Conclusion:
Proper API documentation, test data management, automation, security checks, and performance testing help overcome common API testing challenges.
Practical API Testing Scenario – KidCare Application
To understand how API testing works in a real-world application, consider a hypothetical childcare management application called KidCare.
The application allows parents and teachers to manage children's information, attendance, and other activities.
Below are some practical API test scenarios.
Test Case	API Request	Expected Result
Parent Login	POST /api/login	Login successful with valid credentials
Invalid Login	POST /api/login	Appropriate authentication error
Get Child Details	GET /api/children/101	Child information returned
Add Child	POST /api/children	New child record created
Update Child	PUT /api/children/101	Child information updated
Update Attendance	PATCH /api/attendance/101	Attendance updated
Delete Child	DELETE /api/children/101	Child record deleted or deactivated
Invalid Child ID	GET /api/children/999	Resource not found
Unauthorized Access	GET /api/admin/users	Access denied to unauthorized parent
Missing Required Field	POST /api/children	Validation error returned
Postman test script examples | Postman Docs
REST API Test Automation: Postman Collections | by Andrei Dobra | Medium
Central Swagger — Spring Boot, Open API 3 | by Durgesh Songire | Medium
7
Important API Testing Tools
These are some commonly used tools in software testing:
Tool	Purpose
Postman	Manual and automated API testing
Swagger	API documentation and testing
SoapUI	REST and SOAP API testing
REST Assured	API automation using Java
Pytest	Automated testing using Python
Apache JMeter	API performance and load testing
Playwright	API and browser automation
Conclusion
API Testing is an essential part of software testing because it ensures that different components of an application communicate correctly and exchange accurate information.
It helps identify backend defects, data validation problems, security vulnerabilities, integration failures, and performance issues.
A software tester should understand HTTP methods, status codes, endpoints, headers, parameters, JSON, authentication, authorization, and response validation.
Practical experience with Postman and automation tools such as Python Requests or Pytest can help develop strong API testing skills.
Recommended learning sequence:
1.	Understand API fundamentals.
2.	Learn HTTP methods and status codes.
3.	Understand JSON, headers, parameters, and request bodies.
4.	Practice GET and POST requests in Postman.
5.	Learn PUT, PATCH, and DELETE requests.
6.	Practice positive and negative test scenarios.
7.	Learn authentication and authorization testing.
8.	Explore API automation using Python and Pytest.
This knowledge provides a strong foundation for manual API testing as well as automation testing.

