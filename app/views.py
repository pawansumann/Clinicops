from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Doctor, Payment, Patient, Appointment, RoomAllotment
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required


def BASE(request):
    return render(request, 'base.html')


def home(request):
    context = {
        'total_doctors': Doctor.objects.count(),
        'total_patients': Patient.objects.count(),
        'total_appointments': Appointment.objects.count(),
        'recent_appointments': Appointment.objects.all().order_by('-id')[:5],
    }
    return render(request, 'index.html', context)


# --- APPOINTMENTS ---
def add_appointment(request):
    patients = Patient.objects.all()
    doctors = Doctor.objects.all()

    # Auto Token Number (101 se start hoga)
    last_appt = Appointment.objects.order_by('-id').first()
    next_token = (last_appt.token_number + 1) if last_appt else 101

    if request.method == 'POST':
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        time_slot = f"{start_time} - {end_time}"

        Appointment.objects.create(
            patient_id=request.POST.get('patient'),
            doctor_id=request.POST.get('doctor'),
            department=request.POST.get('department'),
            appointment_date=request.POST.get('appointment_date'),
            time_slot=time_slot,
            token_number=next_token,
            problem=request.POST.get('problem'),
        )
        messages.success(request, f"Successfully Done! Appointment Token #{next_token} Generated.")
        return redirect('add_appointment')

    return render(request, 'add_appointment.html', {
        'patients': patients,
        'doctors': doctors,
        'next_token': next_token,
    })


def all_appointments(request):
    appointments = Appointment.objects.all().order_by('-id')
    return render(request, 'all_appointments.html', {'appointments': appointments})


def delete_appointment(request, pk):
    Appointment.objects.filter(id=pk).delete()
    return redirect('all_appointments')


# --- PATIENTS ---
def add_patient(request):
    if request.method == 'POST':
        Patient.objects.create(
            name=request.POST.get('name'),
            age=request.POST.get('age'),
            phone=request.POST.get('phone'),
            last_visit=request.POST.get('last_visit') or None,
            status=request.POST.get('status', 'Pending'),
        )
        return redirect('all_patients')
    return render(request, 'add_patient.html')


def all_patients(request):
    patients = Patient.objects.all().order_by('-id')
    return render(request, 'all_patients.html', {'patients': patients})

def edit_patient(request, pk):
    patient = Patient.objects.get(id=pk)
    if request.method == 'POST':
        patient.name = request.POST.get('name')
        patient.age = request.POST.get('age')
        patient.phone = request.POST.get('phone')
        patient.last_visit = request.POST.get('last_visit') or None
        patient.status = request.POST.get('status')
        patient.save()
        return redirect('all_patients')
    return render(request, 'edit_patient.html', {'patient': patient})

def delete_patient(request, pk):
    Patient.objects.filter(id=pk).delete()
    return redirect('all_patients')

# --- DOCTORS ---
def add_doctor(request):
    if request.method == 'POST':
        Doctor.objects.create(
            name=request.POST.get('name'),
            specialization=request.POST.get('specialization'),
            fee=request.POST.get('fee'),
            available_time=request.POST.get('available_time'),
        )
        return redirect('all_doctors')
    return render(request, 'add_doctor.html')


def all_doctors(request):
    doctors = Doctor.objects.all().order_by('-id')
    return render(request, 'all_doctors.html', {'doctors': doctors})


def delete_doctor(request, pk):
    Doctor.objects.filter(id=pk).delete()
    return redirect('all_doctors')

def edit_doctor(request, pk):
    doctor = Doctor.objects.get(id=pk)
    if request.method == 'POST':
        doctor.name = request.POST.get('name')
        doctor.specialization = request.POST.get('specialization')
        doctor.fee = request.POST.get('fee')
        doctor.available_time = request.POST.get('available_time')
        doctor.save()
        return redirect('all_doctors')
    return render(request, 'edit_doctor.html', {'doctor': doctor})

# --- PAYMENTS ---
def add_payment(request):
    patients = Patient.objects.all()
    if request.method == 'POST':
        Payment.objects.create(
            patient_id=request.POST.get('patient'),
            amount=request.POST.get('amount'),
            payment_method=request.POST.get('payment_method'),
            status=request.POST.get('status'),
        )
        return redirect('all_payments')
    return render(request, 'add_payment.html', {'patients': patients})


def all_payments(request):
    payments = Payment.objects.all().order_by('-id')
    return render(request, 'all_payments.html', {'payments': payments})


def delete_payment(request, pk):
    Payment.objects.filter(id=pk).delete()
    return redirect('all_payments')

def patient_detail(request, pk):
    patient = Patient.objects.get(id=pk)
    appointments = Appointment.objects.filter(patient=patient).order_by('-id')
    payments = Payment.objects.filter(patient=patient).order_by('-id')
    room_allotments = RoomAllotment.objects.filter(patient=patient)
    return render(request, 'patient_detail.html', {
        'patient': patient,
        'appointments': appointments,
        'payments': payments,
        'room_allotments': room_allotments,
    })


def all_rooms(request):
    rooms = RoomAllotment.objects.all().order_by('-id')
    return render(request, 'all_rooms.html', {'rooms': rooms})


def add_room(request):
    patients = Patient.objects.all()
    doctors = Doctor.objects.all()
    if request.method == 'POST':
        RoomAllotment.objects.create(
            room_number=request.POST.get('room_number'),
            room_type=request.POST.get('room_type'),
            patient_id=request.POST.get('patient'),
            doctor_id=request.POST.get('doctor'),
            allotment_date=request.POST.get('allotment_date'),
            discharge_date=request.POST.get('discharge_date') or None,
            status=request.POST.get('status', 'Allotted'),
        )
        return redirect('all_rooms')
    return render(request, 'add_room.html', {'patients': patients, 'doctors': doctors})


def edit_room(request, pk):
    room = RoomAllotment.objects.get(id=pk)
    patients = Patient.objects.all()
    doctors = Doctor.objects.all()
    if request.method == 'POST':
        room.room_number = request.POST.get('room_number')
        room.room_type = request.POST.get('room_type')
        room.patient_id = request.POST.get('patient')
        room.doctor_id = request.POST.get('doctor')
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


def delete_room(request, pk):
    room = RoomAllotment.objects.get(id=pk)
    room.delete()
    return redirect('all_rooms')

def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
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