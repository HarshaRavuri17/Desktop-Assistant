from backend.codegen import generate_code_file

if __name__ == "__main__":
    prompt = "write a python program to display first hundred prime numbers"
    path = generate_code_file(prompt)
    print("Generated code file:", path)
