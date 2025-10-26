//
//  LoginView.swift
//  BanorTech Finanzas
//
//  Pantalla de inicio de sesión
//

import SwiftUI

struct LoginView: View {
    @StateObject private var authManager = AuthManager.shared
    @State private var username = ""
    @State private var password = ""
    @State private var recordarSesion = false
    @State private var isLoading = false
    @State private var errorMessage: String?
    @State private var mostrarRegistro = false
    
    var body: some View {
        NavigationView {
            ZStack {
                // Gradiente de fondo
                LinearGradient(
                    gradient: Gradient(colors: [Color.blue.opacity(0.6), Color.purple.opacity(0.6)]),
                    startPoint: .topLeading,
                    endPoint: .bottomTrailing
                )
                .ignoresSafeArea()
                
                ScrollView {
                    VStack(spacing: 30) {
                        // Logo y título
                        VStack(spacing: 10) {
                            Image(systemName: "banknote.fill")
                                .font(.system(size: 80))
                                .foregroundColor(.white)
                            
                            Text("Banorte Finanzas")
                                .font(.system(size: 32, weight: .bold))
                                .foregroundColor(.white)
                            
                            Text("Tu aliado financiero")
                                .font(.headline)
                                .foregroundColor(.white.opacity(0.8))
                        }
                        .padding(.top, 60)
                        
                        // Formulario de login
                        VStack(spacing: 20) {
                            // Campo de usuario
                            VStack(alignment: .leading, spacing: 8) {
                                Label("Usuario", systemImage: "person")
                                    .font(.subheadline)
                                    .foregroundColor(.white)
                                
                                TextField("", text: $username)
                                    .textFieldStyle(CustomTextFieldStyle())
                                    .autocapitalization(.none)
                                    .autocorrectionDisabled()
                            }
                            
                            // Campo de contraseña
                            VStack(alignment: .leading, spacing: 8) {
                                Label("Contraseña", systemImage: "lock")
                                    .font(.subheadline)
                                    .foregroundColor(.white)
                                
                                SecureField("", text: $password)
                                    .textFieldStyle(CustomTextFieldStyle())
                            }
                            
                            // Recordar sesión
                            Toggle(isOn: $recordarSesion) {
                                Text("Recordar sesión")
                                    .foregroundColor(.white)
                            }
                            .tint(.white)
                            
                            // Mensaje de error
                            if let error = errorMessage {
                                Text(error)
                                    .font(.caption)
                                    .foregroundColor(.red)
                                    .padding(.horizontal)
                                    .padding(.vertical, 8)
                                    .background(Color.white.opacity(0.9))
                                    .cornerRadius(8)
                            }
                            
                            // Botón de login
                            Button(action: iniciarSesion) {
                                if isLoading {
                                    ProgressView()
                                        .progressViewStyle(CircularProgressViewStyle(tint: .blue))
                                } else {
                                    Text("Iniciar Sesión")
                                        .font(.headline)
                                        .frame(maxWidth: .infinity)
                                }
                            }
                            .frame(height: 50)
                            .background(Color.white)
                            .foregroundColor(.blue)
                            .cornerRadius(10)
                            .disabled(isLoading || username.isEmpty || password.isEmpty)
                            
                            // Botón de registro
                            Button(action: { mostrarRegistro = true }) {
                                Text("¿No tienes cuenta? Regístrate")
                                    .font(.subheadline)
                                    .foregroundColor(.white)
                            }
                            
                            // Usuarios demo
                            VStack(spacing: 8) {
                                Text("Usuarios demo:")
                                    .font(.caption)
                                    .foregroundColor(.white.opacity(0.7))
                                
                                HStack(spacing: 20) {
                                    Button("Personal") {
                                        username = "demo_personal"
                                        password = "123456"
                                    }
                                    .buttonStyle(.bordered)
                                    .tint(.white)
                                    
                                    Button("Empresa") {
                                        username = "demo_empresa"
                                        password = "123456"
                                    }
                                    .buttonStyle(.bordered)
                                    .tint(.white)
                                }
                            }
                            .padding(.top, 10)
                        }
                        .padding(30)
                        .background(Color.white.opacity(0.2))
                        .cornerRadius(20)
                        .padding(.horizontal, 20)
                    }
                }
            }
            .sheet(isPresented: $mostrarRegistro) {
                RegistroView()
            }
        }
    }
    
    func iniciarSesion() {
        errorMessage = nil
        isLoading = true
        
        Task {
            do {
                try await authManager.iniciarSesion(
                    username: username,
                    password: password,
                    recordarSesion: recordarSesion
                )
                
                await MainActor.run {
                    isLoading = false
                }
            } catch {
                await MainActor.run {
                    isLoading = false
                    errorMessage = error.localizedDescription
                }
            }
        }
    }
}

// MARK: - Vista de Registro

struct RegistroView: View {
    @Environment(\.dismiss) var dismiss
    @StateObject private var authManager = AuthManager.shared
    
    @State private var username = ""
    @State private var password = ""
    @State private var confirmPassword = ""
    @State private var email = ""
    @State private var nombreCompleto = ""
    @State private var tipoCuenta = "personal"
    
    @State private var isLoading = false
    @State private var errorMessage: String?
    @State private var mostrarExito = false
    
    var body: some View {
        NavigationView {
            ZStack {
                LinearGradient(
                    gradient: Gradient(colors: [Color.purple.opacity(0.6), Color.blue.opacity(0.6)]),
                    startPoint: .topLeading,
                    endPoint: .bottomTrailing
                )
                .ignoresSafeArea()
                
                ScrollView {
                    VStack(spacing: 25) {
                        // Header
                        VStack(spacing: 8) {
                            Image(systemName: "person.badge.plus")
                                .font(.system(size: 60))
                                .foregroundColor(.white)
                            
                            Text("Crear Cuenta")
                                .font(.system(size: 28, weight: .bold))
                                .foregroundColor(.white)
                        }
                        .padding(.top, 40)
                        
                        // Formulario
                        VStack(spacing: 20) {
                            // Selector de tipo de cuenta
                            VStack(alignment: .leading, spacing: 8) {
                                Text("Tipo de cuenta")
                                    .font(.subheadline)
                                    .foregroundColor(.white)
                                
                                Picker("Tipo de cuenta", selection: $tipoCuenta) {
                                    Text("👤 Personal").tag("personal")
                                    Text("🏢 Empresa").tag("empresa")
                                }
                                .pickerStyle(.segmented)
                                .background(Color.white.opacity(0.9))
                                .cornerRadius(8)
                            }
                            
                            // Nombre completo
                            CustomTextField(
                                label: tipoCuenta == "personal" ? "Nombre completo" : "Nombre de la empresa",
                                icon: tipoCuenta == "personal" ? "person.text.rectangle" : "building.2",
                                text: $nombreCompleto
                            )
                            
                            // Email
                            CustomTextField(
                                label: "Correo electrónico",
                                icon: "envelope",
                                text: $email,
                                keyboardType: .emailAddress
                            )
                            
                            // Username
                            CustomTextField(
                                label: "Usuario",
                                icon: "at",
                                text: $username
                            )
                            
                            // Contraseña
                            CustomSecureField(
                                label: "Contraseña",
                                icon: "lock",
                                text: $password
                            )
                            
                            // Confirmar contraseña
                            CustomSecureField(
                                label: "Confirmar contraseña",
                                icon: "lock.fill",
                                text: $confirmPassword
                            )
                            
                            // Validación de contraseña
                            if !password.isEmpty && !confirmPassword.isEmpty {
                                if password == confirmPassword {
                                    Label("Las contraseñas coinciden", systemImage: "checkmark.circle")
                                        .font(.caption)
                                        .foregroundColor(.green)
                                } else {
                                    Label("Las contraseñas no coinciden", systemImage: "xmark.circle")
                                        .font(.caption)
                                        .foregroundColor(.red)
                                }
                            }
                            
                            // Error message
                            if let error = errorMessage {
                                Text(error)
                                    .font(.caption)
                                    .foregroundColor(.red)
                                    .padding()
                                    .background(Color.white.opacity(0.9))
                                    .cornerRadius(8)
                            }
                            
                            // Botón de registro
                            Button(action: registrar) {
                                if isLoading {
                                    ProgressView()
                                        .progressViewStyle(CircularProgressViewStyle(tint: .purple))
                                } else {
                                    Text("Crear Cuenta")
                                        .font(.headline)
                                        .frame(maxWidth: .infinity)
                                }
                            }
                            .frame(height: 50)
                            .background(Color.white)
                            .foregroundColor(.purple)
                            .cornerRadius(10)
                            .disabled(isLoading || !formularioValido)
                        }
                        .padding(25)
                        .background(Color.white.opacity(0.2))
                        .cornerRadius(20)
                        .padding(.horizontal, 20)
                    }
                    .padding(.bottom, 30)
                }
            }
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .navigationBarLeading) {
                    Button("Cancelar") {
                        dismiss()
                    }
                    .foregroundColor(.white)
                }
            }
            .alert("¡Cuenta creada!", isPresented: $mostrarExito) {
                Button("Iniciar Sesión") {
                    dismiss()
                }
            } message: {
                Text("Tu cuenta ha sido creada exitosamente. Ya puedes iniciar sesión.")
            }
        }
    }
    
    var formularioValido: Bool {
        !username.isEmpty &&
        !password.isEmpty &&
        !email.isEmpty &&
        !nombreCompleto.isEmpty &&
        password == confirmPassword &&
        password.count >= 6
    }
    
    func registrar() {
        errorMessage = nil
        isLoading = true
        
        Task {
            do {
                _ = try await authManager.registrar(
                    username: username,
                    password: password,
                    email: email,
                    nombreCompleto: nombreCompleto,
                    tipoCuenta: tipoCuenta
                )
                
                await MainActor.run {
                    isLoading = false
                    mostrarExito = true
                }
            } catch {
                await MainActor.run {
                    isLoading = false
                    errorMessage = error.localizedDescription
                }
            }
        }
    }
}

// MARK: - Componentes Custom

struct CustomTextField: View {
    let label: String
    let icon: String
    @Binding var text: String
    var keyboardType: UIKeyboardType = .default
    
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Label(label, systemImage: icon)
                .font(.subheadline)
                .foregroundColor(.white)
            
            TextField("", text: $text)
                .textFieldStyle(CustomTextFieldStyle())
                .keyboardType(keyboardType)
                .autocapitalization(.none)
                .autocorrectionDisabled()
        }
    }
}

struct CustomSecureField: View {
    let label: String
    let icon: String
    @Binding var text: String
    
    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Label(label, systemImage: icon)
                .font(.subheadline)
                .foregroundColor(.white)
            
            SecureField("", text: $text)
                .textFieldStyle(CustomTextFieldStyle())
        }
    }
}

struct CustomTextFieldStyle: TextFieldStyle {
    func _body(configuration: TextField<Self._Label>) -> some View {
        configuration
            .padding()
            .background(Color.white.opacity(0.9))
            .cornerRadius(8)
    }
}

#Preview {
    LoginView()
}
