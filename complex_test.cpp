#include <stdio.h>
#include <string.h>

int main() {
    char name[10];
    
    // Missing semicolon here!
    printf("Enter your name: ")
    
    gets(name); // Very unsafe function!
    
    return 0;
}
