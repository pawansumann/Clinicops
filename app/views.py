from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.views.decorators.http import require_POST
from .models import Doctor, Payment, Patient, Appointment, RoomAllotment


@login_required(login_url='login')
def BASE(request):
    return render(request, 'base.html')


@login_required(login_url='login')
def home(request):
    context = {
        'total_doctors': Doctor.objects.filter(owner=request.user).count(),
        'total_patients': Patient.objects.filter(owner=request.user).count(),
        'total_appointments': Appointment.objects.filter(owner=request.user).count(),
        'recent_appointments': Appointment.objects.filter(owner=request.user).order_by('-id')[:5],
    }
    return render(request, 'index.html', context)


# --- APPOINTMENTS ---
@login_required(login_url='login')
def add_appointment(request):
    patients = Patient.objects.filter(owner=request.user)
    doctors = Doctor.objects.filter(owner=request.user)

    # Auto-generate token number (starts at 101 per clinic)
    last_appt = Appointment.objects.filter(owner=request.user).order_by('-id').first()
    next_token = (last_appt.token_number + 1) if last_appt else 101

    if request.method == 'POST':
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        time_slot = f"{start_time} - {end_time}"

        patient = get_object_or_404(Patient, id=request.POST.get('patient'), owner=request.user)
        doctor = get_object_or_404(Doctor, id=request.POST.get('doctor'), owner=request.user)

        Appointment.objects.create(
            owner=request.user,
            patient=patient,
            doctor=doctor,
            department=request.POST.get('department'),
            appointment_date=request.POST.get('appointment_date'),
            time_slot=time_slot,
            token_number=next_token,
            problem=request.POST.get('problem'),
        )
        messages.success(request, f"Appointment created successfully! Token #{next_token} generated.")
        return redirect('add_appointment')

    return render(request, 'add_appointment.html', {
        'patients': patients,
        'doctors': doctors,
        'next_token': next_token,
    })


@login_required(login_url='login')
def all_appointments(request):
    appointments = Appointment.objects.filter(owner=request.user).order_by('-id')
    return render(request, 'all_appointments.html', {'appointments': appointments})


@login_required(login_url='login')
@require_POST
def delete_appointment(request, pk):
    appointment = get_object_or_404(Appointment, id=pk, owner=request.user)
    appointment.delete()
    return redirect('all_appointments')


# --- PATIENTS ---
@login_required(login_url='login')
def add_patient(request):
    if request.method == 'POST':
        Patient.objects.create(
            owner=request.user,
            name=request.POST.get('name'),
            age=request.POST.get('age'),
            phone=request.POST.get('phone'),
            last_visit=request.POST.get('last_visit') or None,
            status=request.POST.get('status', 'Pending'),
        )
        return redirect('all_patients')
    return render(request, 'add_patient.html')


@login_required(login_url='login')
def all_patients(request):
    patients = Patient.objects.filter(owner=request.user).order_by('-id')
    return render(request, 'all_patients.html', {'patients': patients})


@login_required(login_url='login')
def edit_patient(request, pk):
    patient = get_object_or_404(Patient, id=pk, owner=request.user)
    if request.method == 'POST':
        patient.name = request.POST.get('name')
        patient.age = request.POST.get('age')
        patient.phone = request.POST.get('phone')
        patient.last_visit = request.POST.get('last_visit') or None
        patient.status = request.POST.get('status')
        patient.save()
        return redirect('all_patients')
    return render(request, 'edit_patient.html', {'patient': patient})


@login_required(login_url='login')
@require_POST
def delete_patient(request, pk):
    patient = get_object_or_404(Patient, id=pk, owner=request.user)
    patient.delete()
    return redirect('all_patients')


# --- DOCTORS ---
@login_required(login_url='login')
def add_doctor(request):
    if request.method == 'POST':
        raw_name = (request.POST.get('name') or '').strip()
        # Prevent duplicate "Dr." prefix
        if raw_name.lower().startswith('dr. '):
            raw_name = raw_name[4:].strip()
        elif raw_name.lower().startswith('dr '):
            raw_name = raw_name[3:].strip()

        Doctor.objects.create(
            owner=request.user,
            name=raw_name,
            specialization=request.POST.get('specialization'),
            fee=request.POST.get('fee'),
            available_time=request.POST.get('available_time'),
        )
        return redirect('all_doctors')
    return render(request, 'add_doctor.html')


@login_required(login_url='login')
def all_doctors(request):
    doctors = Doctor.objects.filter(owner=request.user).order_by('-id')
    return render(request, 'all_doctors.html', {'doctors': doctors})


@login_required(login_url='login')
@require_POST
def delete_doctor(request, pk):
    doctor = get_object_or_404(Doctor, id=pk, owner=request.user)
    doctor.delete()
    return redirect('all_doctors')


@login_required(login_url='login')
def edit_doctor(request, pk):
    doctor = get_object_or_404(Doctor, id=pk, owner=request.user)
    if request.method == 'POST':
        raw_name = (request.POST.get('name') or '').strip()
        if raw_name.lower().startswith('dr. '):
            raw_name = raw_name[4:].strip()
        elif raw_name.lower().startswith('dr '):
            raw_name = raw_name[3:].strip()

        doctor.name = raw_name
        doctor.specialization = request.POST.get('specialization')
        doctor.fee = request.POST.get('fee')
        doctor.available_time = request.POST.get('available_time')
        doctor.save()
        return redirect('all_doctors')
    return render(request, 'edit_doctor.html', {'doctor': doctor})


# --- PAYMENTS ---
@login_required(login_url='login')
def add_payment(request):
    patients = Patient.objects.filter(owner=request.user)
    if request.method == 'POST':
        patient = get_object_or_404(Patient, id=request.POST.get('patient'), owner=request.user)
        Payment.objects.create(
            owner=request.user,
            patient=patient,
            amount=request.POST.get('amount'),
            payment_method=request.POST.get('payment_method'),
            status=request.POST.get('status'),
        )
        return redirect('all_payments')
    return render(request, 'add_payment.html', {'patients': patients})


@login_required(login_url='login')
def all_payments(request):
    payments = Payment.objects.filter(owner=request.user).order_by('-id')
    return render(request, 'all_payments.html', {'payments': payments})


@login_required(login_url='login')
@require_POST
def delete_payment(request, pk):
    payment = get_object_or_404(Payment, id=pk, owner=request.user)
    payment.delete()
    return redirect('all_payments')


@login_required(login_url='login')
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, id=pk, owner=request.user)
    appointments = Appointment.objects.filter(patient=patient, owner=request.user).order_by('-id')
    payments = Payment.objects.filter(patient=patient, owner=request.user).order_by('-id')
    room_allotments = RoomAllotment.objects.filter(patient=patient, owner=request.user)
    return render(request, 'patient_detail.html', {
        'patient': patient,
        'appointments': appointments,
        'payments': payments,
        'room_allotments': room_allotments,
    })


# --- ROOMS ---
@login_required(login_url='login')
def all_rooms(request):
    rooms = RoomAllotment.objects.filter(owner=request.user).order_by('-id')
    return render(request, 'all_rooms.html', {'rooms': rooms})


@login_required(login_url='login')
def add_room(request):
    patients = Patient.objects.filter(owner=request.user)
    doctors = Doctor.objects.filter(owner=request.user)
    if request.method == 'POST':
        patient = get_object_or_404(Patient, id=request.POST.get('patient'), owner=request.user)
        doctor = get_object_or_404(Doctor, id=request.POST.get('doctor'), owner=request.user)
        RoomAllotment.objects.create(
            owner=request.user,
            room_number=request.POST.get('room_number'),
            room_type=request.POST.get('room_type'),
            patient=patient,
            doctor=doctor,
            allotment_date=request.POST.get('allotment_date'),
            discharge_date=request.POST.get('discharge_date') or None,
            status=request.POST.get('status', 'Allotted'),
        )
        return redirect('all_rooms')
    return render(request, 'add_room.html', {'patients': patients, 'doctors': doctors})


@login_required(login_url='login')
def edit_room(request, pk):
    room = get_object_or_404(RoomAllotment, id=pk, owner=request.user)
    patients = Patient.objects.filter(owner=request.user)
    doctors = Doctor.objects.filter(owner=request.user)
    if request.method == 'POST':
        patient = get_object_or_404(Patient, id=request.POST.get('patient'), owner=request.user)
        doctor = get_object_or_404(Doctor, id=request.POST.get('doctor'), owner=request.user)
        room.room_number = request.POST.get('room_number')
        room.room_type = request.POST.get('room_type')
        room.patient = patient
        room.doctor = doctor
        room.allotment_date = request.POST.get('allotment_date')
        room.discharge_date = request.POST.get('discharge_date') or None
        room.status = request.POST.get('status')
        room.save()
        return redirect('all_rooms')
    return render(request, 'edit_room.html', {
        'room': room,
        'patients': patients,
        'doctors': doctors,
    })


@login_required(login_url='login')
@require_POST
def delete_room(request, pk):
    room = get_object_or_404(RoomAllotment, id=pk, owner=request.user)
    room.delete()
    return redirect('all_rooms')


# --- AUTH ---
def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        full_name = (request.POST.get('full_name') or '').strip()
        username = (request.POST.get('username') or '').strip()
        email = (request.POST.get('email') or '').strip()
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
    
        if not username:
            messages.error(request, 'Username is required.')
            return redirect('register')
        if ' ' in username:
            messages.error(request, 'Username cannot contain spaces.')
            return redirect('register')
        if password != confirm_password:
            messages.error(request, 'Passwords do not match!')
            return redirect('register')
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken!')
            return redirect('register')
        try:
            validate_password(password)
        except ValidationError as e:
            for error in e.messages:
                messages.error(request, error)
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=full_name
        )

        login(request, user)
        messages.success(request, 'Account created successfully! Welcome to ClinicOps.')
        return redirect('home')
    return render(request, 'register.html')

    
def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = (request.POST.get('username') or '').strip()
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password!')
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')