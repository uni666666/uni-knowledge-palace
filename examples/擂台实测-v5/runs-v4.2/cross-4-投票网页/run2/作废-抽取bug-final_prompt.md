rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /codes/{code} {
      allow read, write: if request.auth != null
        && request.auth.token.email == "[补充：班长邮箱]";
    }
    match /votes/{code} {
      allow read: if true;
      allow create: if exists(/databases/$(database)/documents/codes/$(code))
        && request.resource.data.keys().hasOnly(['choice'])
        && request.resource.data.choice is int
        && request.resource.data.choice >= 0
        && request.resource.data.choice < 5;
      allow update, delete: if false;
    }
  }
}