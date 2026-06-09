import json
from web3 import Web3
from datetime import datetime
from django.contrib import messages
from django.core.paginator import Paginator
from django.shortcuts import render,redirect,HttpResponse
import os
from django.http import JsonResponse

url = 'http://127.0.0.1:8545'  # default Ganache RPC
web3 = Web3(Web3.HTTPProvider(url))
address = web3.to_checksum_address("0xe0cBab289C308F3E9D9F0CAc5Df1B08837B2156e")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
json_path = os.path.join(BASE_DIR, 'contract', 'build', 'contracts', 'HealthCareStore.json')

with open(json_path) as abi_file:
    abi_json = json.load(abi_file)
    abi = abi_json['abi']  # make sure you extract only the ABI, not the full JSON

contract = web3.eth.contract(address=address,abi=abi)

def owner(request):
	return render(request, 'main_app/admin.html')

def getwithdrawHistory():
	withdrawData = []
	count = contract.functions.withdrawCount().call()
	for i in range(count):  # 👈 just i, not i+1
		withdrawl = contract.functions.withdrawHistoryList(i).call()
		withdrawData.append(withdrawl)
	return withdrawData


def getDonationHistory():
	donationData = []
	count = contract.functions.donorCount().call()
	for i in range(count):
		donation = contract.functions.donationHistoryList(i+1).call()
		donationData.append(donation)
	return donationData 

def getDoctorId():
    docIds = []
    count = contract.functions.doctorCount().call()
    for i in range(count):
        docId = contract.functions.docAddressList(i).call()  # Changed i+1 to i
        docIds.append(docId)
    return docIds

def getPatientId():
	pidList = []
	count = contract.functions.pidCount().call()
	for i in range(count):
		pids = contract.functions.pidList(i+1).call()
		pidList.append(pids)
	return pidList

def base(request):
	owner = contract.functions.owner().call()
	print(owner)
	doctorList = []
	docIds = getDoctorId()
	for docId in docIds:
		doctor = contract.functions.doctorDetailList(docId).call()
		doctorList.append(doctor)
	
	context = {
		"doctors":doctorList
	}
	return render(request,'main_app/index.html',context)

def patients(request):
	patientsList = []
	docs = getDoctorId()
	pids = getPatientId()
	for pid in pids:
		patient=contract.functions.patientList(pid).call()
		patientsList.append(patient)
	new_list = []
	for data in patientsList:
		old_time = int(data[0])
		real_time = datetime.utcfromtimestamp(old_time).strftime('%Y-%m-%d %H:%M:%S')
		data[0]=real_time
		new_list.append(data)
	# print(new_list)
	context = {
		"patients":new_list,
		"doctors":docs
	}
	return render(request, 'main_app/patients.html',context)


def patientDonation(request):
	patientsList = []
	pids = getPatientId()
	for pid in pids:
		patient=contract.functions.patientList(pid).call()
		patientsList.append(patient)
	new_list = []
	for data in patientsList:
		old_time = int(data[0])
		real_time = datetime.utcfromtimestamp(old_time).strftime('%Y-%m-%d %H:%M:%S')
		data[0]=real_time
		new_list.append(data)
	# print(new_list)
	context = {
		"patients":new_list
	}
	return render(request, 'main_app/patientsDonations.html',context)
print("PID Count:", contract.functions.pidCount().call())

def get_contract_abi(request):
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    json_path = os.path.join(BASE_DIR, 'contract', 'build', 'contracts', 'HealthCareStore.json')
    with open(json_path) as f:
        abi_json = json.load(f)
        return JsonResponse({'abi': abi_json['abi']}, safe=False)
def patientDatabase(request):
	patientsList = []
	pids = getPatientId()
	for pid in pids:
		patient=contract.functions.patientList(pid).call()
		patientsList.append(patient)
	new_list = []
	for data in patientsList:
		old_time = int(data[0])
		real_time = datetime.utcfromtimestamp(old_time).strftime('%Y-%m-%d %H:%M:%S')
		data[0]=real_time
		new_list.append(data)
	
	
	context = {
		"datas":new_list
	}
	return render(request, 'main_app/patientsDataBase.html',context)

def addPatients(request):

	return render(request, 'main_app/addPatients.html')

def addDoctor(request):
	return render(request, 'main_app/addDoctor.html')

def donationData(request):
	new_list = []
	donationData = getDonationHistory()
	for data in donationData:
		old_time = int(data[2])
		real_time = datetime.utcfromtimestamp(old_time).strftime('%Y-%m-%d %H:%M:%S')
		data[2]=real_time
		new_list.append(data)
	
	context = {
		"datas":new_list
	}
	return render(request, 'main_app/donationTable.html',context)

def donationPage(request):
	patientsList = []
	pids = getPatientId()
	for pid in pids:
		patient=contract.functions.patientList(pid).call()
		patientsList.append(patient)
	new_list = []
	for data in patientsList:
		old_time = int(data[0])
		real_time = datetime.utcfromtimestamp(old_time).strftime('%Y-%m-%d %H:%M:%S')
		data[0]=real_time
		new_list.append(data)
		print("PIDs:", pids)

	print(new_list)
	context = {
		"patients":new_list,
		
	}
	print("Patients:", new_list)
	return render(request, 'main_app/donateTopatients.html',context)

def withdrawData(request):
	new_list = []
	withdrawData=getwithdrawHistory()
	for data in withdrawData:
		old_time = int(data[2])
		real_time = datetime.utcfromtimestamp(old_time).strftime('%Y-%m-%d %H:%M:%S')
		data[2]=real_time
		new_list.append(data)
	
	context = {
		"datas":new_list
	}
	return render(request, 'main_app/withdrawTable.html',context)

def donate(request,pid):
	context={
		'pid':pid
	}
	return render(request, 'main_app/donation.html',context)
from django.utils.safestring import mark_safe
def sign(request,pid):
	patient=contract.functions.patientList(pid).call()
	ipfsHash = patient[6]
	docs = getDoctorId()
	
	context={
		'pid':pid,
		'ipfsHash':ipfsHash,
		'doctors': mark_safe(json.dumps(docs))
	}
	return render(request, 'main_app/sign.html',context)

def withdrawAmount(request, pid):
	context={
		'pid':pid
	}
	return render(request, 'main_app/withdrawAmount.html', context)

def transferDonation(request,pid):
	context={
		'pid':pid
	}
	return render(request, 'main_app/transferDonation.html', context)


def errorPage(request):
	return render(request, 'main_app/errorPage.html')