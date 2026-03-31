#include <iostream>

class Student {
public:
    int id;
    // We are going to initialize a field 'gpa' that does not exist in the class definition!
    Student() : gpa(0.0) {}
};

int main() {
    try {
        Student s;
        std::cout << "Student created with ID " << s.id << std::endl;
    } 
    catch (...) { // SECURITY WARNING: Unsafe catch-all exception handler
        std::cout << "An unknown error occurred." << std::endl;
    }
    
    return 0;
}
