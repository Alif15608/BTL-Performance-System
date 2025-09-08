from django.db import connection
from django.shortcuts import render, redirect, HttpResponse
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime
import pytz
from django.http import JsonResponse
import json
from .models import Job
import csv

def SignupPage(request):
    if request.method == 'POST':
        uname = request.POST.get('username')
        email = request.POST.get('email')
        pass1 = request.POST.get('password1')
        pass2 = request.POST.get('password2')
        roleid = request.POST.get('roleid')
        firstname = request.POST.get('fname')
        lastname = request.POST.get('lname')

        if pass1 != pass2:
            return HttpResponse("Your password and confirm password do not match!")
        else:
            if roleid == '1':  # '1' indicates superuser
                my_user = User.objects.create_superuser(
                    username=uname,
                    email=email,
                    password=pass1,
                    first_name=firstname,
                    last_name=lastname
                )
            else:
                my_user = User.objects.create_user(
                    username=uname,
                    email=email,
                    password=pass1,
                    first_name=firstname,
                    last_name=lastname
                )
            
            login(request, my_user)
            return redirect('login')  
    
    return render(request, 'signup.html')

def loginPage(request):
    error_message = None
    if request.method == 'POST':
        uname = request.POST.get('username')
        pass1 = request.POST.get('password')
        rememberme = request.POST.get('remember_me')
        user = authenticate(request, username=uname, password=pass1)
        if user is not None:
            login(request, user)
            if rememberme:
                request.session.set_expiry(604800)  
            else:
                request.session.set_expiry(600) 
            return redirect('home')
        else:
            error_message = "Invalid Credential !!!"
    return render(request, 'login.html', {'error_message': error_message})

@login_required(login_url='login')
def HomePage(request):
    jobs = Job.objects.order_by('-CreationTime')[:10]
    return render(request, 'home.html', {'user': request.user, 'jobs': jobs})


def LogoutPage(request):
    logout(request)
    return redirect('login')

@login_required(login_url='login')
def CdrPage(request):
    return render(request, 'home.html',{'user': request.user})

@login_required(login_url='login')
def DomesticPage(request):
    results = None 
    error_message = None    
    outgoing_routes = []
    search_performed = False
    total_records = 0
    current_page = int(request.POST.get('page', 1))  # Default to page 1

    call_statistic = request.POST.get('call_stat', None)
    incoming_provider = request.POST.get('provider', None)
    outgoing_provider = request.POST.get('outgoing_provider', None)
    incoming_route = request.POST.get('incoming_ans_route', None)
    outgoing_route = request.POST.get('outgoingANSrouteInput', None)

    current_date = datetime.now().strftime('%Y-%m-%d')
    current_time = datetime.now().strftime('%H:%M:%S')

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        provider_id = request.GET.get('provider_id', None)
        if provider_id:
            try:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        SELECT RouteName, Description FROM btl_performance.route 
                        WHERE idPartner = %s
                    """, [provider_id])
                    filtered_routes = cursor.fetchall()
                    routes = [{'route_name': row[0], 'description': row[1]} for row in filtered_routes]
                outgoing_routes = routes
                return JsonResponse({'routes': routes})
            except Exception as e:
                return JsonResponse({'error': str(e)})

    if request.method == 'POST':
        start_date = request.POST.get('start_date', '').strip()
        start_time = request.POST.get('start_time', '').strip()
        start_mili = '000000'

        end_date = request.POST.get('end_date', '').strip()
        end_time = request.POST.get('end_time', '').strip()
        end_mili = '999999'

        if start_date and start_time and end_date and end_time:
            start_datetime = f"{start_date} {start_time}.{start_mili}"
            end_datetime = f"{end_date} {end_time}.{end_mili}"
            try:
                start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
                end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

                start_day = start_datetime_obj.day
                end_day = end_datetime_obj.day

                start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
                end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

                if start_day > end_day:
                    table_names = [f"btl_performance.cdr_dom{str(i).zfill(2)}" for i in range(start_day, 32)]
                    table_names += [f"btl_performance.cdr_dom{str(i).zfill(2)}" for i in range(1, end_day + 1)]
                else:
                    table_names = [f"btl_performance.cdr_dom{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

                #call_statistic = request.POST.get('call_stat')
                #incoming_provider = request.POST.get('provider')
                #outgoing_provider = request.POST.get('outgoing_provider')
                #incoming_route = request.POST.get('incoming_ans_route') 
                #outgoing_route = request.POST.get('outgoingANSrouteInput')

                base_query = """
                SELECT ca.StartTime, ca.EndTime, ca.OriginatingCallingNumber, 
                    ca.OriginatingCalledNumber, ca.OriginatingIP, 
                    ca.TerminatingIP, ca.DurationSec, ca.EgressQ850CauseCodeValue,
                    ca.IngressReleaseCodeValue, 
                    ca.IncomingRoute, ca.OutgoingRoute,
                    partner_in.PartnerName AS InPartnerName, 
                    partner_out.PartnerName AS OutPartnerName
                FROM {table} AS ca 
                LEFT JOIN btl_performance.partner AS partner_in ON ca.InPartnerId = partner_in.idPartner 
                RIGHT JOIN btl_performance.partner AS partner_out ON ca.OutPartnerId = partner_out.idPartner
                WHERE ca.StartTime >= %s AND ca.StartTime <= %s
                """
                queries = []
                all_params = []
                for table in table_names:
                    query = base_query.format(table=table)
                    params = [start_datetime, end_datetime]

                    if call_statistic == '1':  
                        query += " AND ca.DurationSec > 0"
                    elif call_statistic == '2':  
                        query += " AND ca.DurationSec = 0"

                    if incoming_provider:
                        query += " AND partner_in.idPartner = %s"
                        params.append(incoming_provider)

                    if outgoing_provider:
                        query += " AND partner_out.idPartner = %s"
                        params.append(outgoing_provider)

                    if incoming_route:
                        query += " AND ca.IncomingRoute = %s"
                        params.append(incoming_route)
                    if outgoing_route:
                        query += " AND ca.OutgoingRoute = %s"
                        params.append(outgoing_route)

                    queries.append(query)
                    all_params.extend(params)

                union_query = " UNION ALL ".join(queries)

                # Add pagination
                limit = 20000
                offset = (current_page - 1) * limit
                final_query = f"""
                SELECT * FROM (
                    {union_query}
                ) AS combined_results
                LIMIT %s OFFSET %s
                """
                final_params = all_params + [limit, offset]

                with connection.cursor() as cursor:
                    cursor.execute(final_query, final_params)
                    results = cursor.fetchall()
                    count_query = f"SELECT COUNT(*) FROM ({union_query}) AS total_count"
                    cursor.execute(count_query, all_params)
                    total_records = cursor.fetchone()[0]

                results = [
                    {
                        'StartTime': row[0],
                        'EndTime': row[1],
                        'OriginatingCallingNumber': row[2],
                        'OriginatingCalledNumber': row[3],
                        'OriginatingIP': row[4],
                        'TerminatingIP': row[5],
                        'DurationSec': row[6],
                        'EgressQ850CauseCodeValue': row[7],
                        'IngressReleaseCodeValue': row[8],
                        'IncomingRoute': row[9],   
                        'OutgoingRoute': row[10],  
                        'InPartnerName': row[11],  
                        'OutPartnerName': row[12]  
                    }
                    for row in results
                ]

                search_performed = True  # ✅ Only after processing is done

            except ValueError:
                error_message = "Invalid date/time format. Please enter valid dates and times."

        else:
            error_message = "Please provide both start and end date/time."

        return render(request, 'domestic.html', {'results': results, 'error_message': error_message,
            'outgoing_routes': outgoing_routes,
            'start_date': start_date,
            'start_time': start_time,
            'end_date': end_date,
            'end_time': end_time,
            'call_stat': call_statistic,
            'provider': incoming_provider,
            'outgoing_provider': outgoing_provider,
            'incoming_ans_route': incoming_route,
            'outgoingANSrouteInput': outgoing_route,
            'current_page': current_page,
            'total_records': total_records,
            'search_performed': search_performed,})

    return render(request, 'domestic.html', 
                  {'outgoing_routes': outgoing_routes, 'error_message': error_message,
                    'start_date': current_date, 
                    'start_time': current_time,
                    'end_date': current_date, 
                    'end_time': current_time,
                    'search_performed': search_performed,})

@login_required(login_url='login')
def IntIncPage(request):
    results = None 
    error_message = None    
    outgoing_routes = []
    search_performed = False
    total_records = 0
    current_page = int(request.POST.get('page', 1))  # Default to page 1

    call_statistic = request.POST.get('call_stat')
    incoming_provider = request.POST.get('provider')
    outgoing_provider = request.POST.get('outgoing_provider')
    incoming_route = request.POST.get('incoming_ans_route') 
    outgoing_route = request.POST.get('outgoingANSrouteInput')

    current_date = datetime.now().strftime('%Y-%m-%d')
    current_time = datetime.now().strftime('%H:%M:%S') 

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        provider_id = request.GET.get('provider_id', None)
        if provider_id:
            try:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        SELECT RouteName, Description FROM btl_performance.route 
                        WHERE idPartner = %s
                    """, [provider_id])
                    filtered_routes = cursor.fetchall()
                    routes = [{'route_name': row[0], 'description': row[1]} for row in filtered_routes]
                outgoing_routes = routes
                return JsonResponse({'routes': routes})
            except Exception as e:
                return JsonResponse({'error': str(e)})

    if request.method == 'POST':
        start_date = request.POST.get('start_date', '').strip()
        start_time = request.POST.get('start_time', '').strip()
        start_mili = '000000'

        end_date = request.POST.get('end_date', '').strip()
        end_time = request.POST.get('end_time', '').strip()
        end_mili = '999999'

        if start_date and start_time and end_date and end_time:
            start_datetime = f"{start_date} {start_time}.{start_mili}"
            end_datetime = f"{end_date} {end_time}.{end_mili}"
            try:
                start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
                end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

                start_day = start_datetime_obj.day
                end_day = end_datetime_obj.day

                start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
                end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

                if start_day > end_day:
                    table_names = [f"btl_performance.cdr_intinc{str(i).zfill(2)}" for i in range(start_day, 32)]
                    table_names += [f"btl_performance.cdr_intinc{str(i).zfill(2)}" for i in range(1, end_day + 1)]
                else:
                    table_names = [f"btl_performance.cdr_intinc{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

                base_query = """
                SELECT ca.StartTime, ca.EndTime, ca.OriginatingCallingNumber, 
                    ca.OriginatingCalledNumber, ca.OriginatingIP, 
                    ca.TerminatingIP, ca.DurationSec, ca.EgressQ850CauseCodeValue,
                    ca.IngressReleaseCodeValue, 
                    ca.IncomingRoute, ca.outgoingRoute,
                    partner_in.PartnerName AS InPartnerName, 
                    partner_out.PartnerName AS OutPartnerName
                FROM {table} as ca
                LEFT JOIN btl_performance.partner AS partner_in ON ca.InPartnerId = partner_in.idPartner 
                RIGHT JOIN btl_performance.partner AS partner_out ON ca.OutPartnerId = partner_out.idPartner
                WHERE ca.StartTime >= %s AND ca.StartTime <= %s
                """
                queries = []
                all_params = []

                for table in table_names:
                    query = base_query.format(table=table)
                    params = [start_datetime, end_datetime]

                    if call_statistic == '1':  
                        query += " AND ca.DurationSec > 0"
                    elif call_statistic == '2':  
                        query += " AND ca.DurationSec = 0"

                    if incoming_provider:
                        query += " AND partner_in.idPartner = %s"
                        params.append(incoming_provider)

                    if outgoing_provider:
                        query += " AND partner_out.idPartner = %s"
                        params.append(outgoing_provider)

                    if incoming_route:
                        query += " AND ca.IncomingRoute = %s"
                        params.append(incoming_route)
                    if outgoing_route:
                        query += " AND ca.OutgoingRoute = %s"
                        params.append(outgoing_route)

                    queries.append(query)
                    all_params.extend(params)
                
                union_query = " UNION ALL ".join(queries)

                # Add pagination
                limit = 20000
                offset = (current_page - 1) * limit
                final_query = f"""
                SELECT * FROM (
                    {union_query}
                ) AS combined_results
                LIMIT %s OFFSET %s
                """
                final_params = all_params + [limit, offset]

                with connection.cursor() as cursor:
                    cursor.execute(final_query, final_params)
                    results = cursor.fetchall()
                    count_query = f"SELECT COUNT(*) FROM ({union_query}) AS total_count"
                    cursor.execute(count_query, all_params)
                    total_records = cursor.fetchone()[0]

                results = [
                    {
                        'StartTime': row[0],
                        'EndTime': row[1],
                        'OriginatingCallingNumber': row[2],
                        'OriginatingCalledNumber': row[3],
                        'OriginatingIP': row[4],
                        'TerminatingIP': row[5],
                        'DurationSec': row[6],
                        'EgressQ850CauseCodeValue': row[7],
                        'IngressReleaseCodeValue': row[8],
                        'IncomingRoute': row[9],   
                        'OutgoingRoute': row[10],  
                        'InPartnerName': row[11],  
                        'OutPartnerName': row[12]  
                    }
                    for row in results
                ]

                search_performed = True  # ✅ Only after processing is done

            except ValueError:
                error_message = "Invalid date/time format. Please enter valid dates and times."

        else:
            error_message = "Please provide both start and end date/time."

        return render(request, 'intinc.html', {'results': results, 'error_message': error_message,
            'outgoing_routes': outgoing_routes,
            'start_date': start_date,
            'start_time': start_time,
            'end_date': end_date,
            'end_time': end_time,
            'call_stat': call_statistic,
            'provider': incoming_provider,
            'outgoing_provider': outgoing_provider,
            'incoming_ans_route': incoming_route,
            'outgoingANSrouteInput': outgoing_route,
            'current_page': current_page,
            'total_records': total_records,
            'search_performed': search_performed,})

    return render(request, 'intinc.html', 
                  {'outgoing_routes': outgoing_routes, 'error_message': error_message,
                    'start_date': current_date, 
                    'start_time': current_time,
                    'end_date': current_date, 
                    'end_time': current_time,
                    'search_performed': search_performed,})

@login_required(login_url='login')
def IntOutPage(request):
    results = None 
    error_message = None    
    outgoing_routes = []
    search_performed = False
    total_records = 0
    current_page = int(request.POST.get('page', 1))  # Default to page 1

    call_statistic = request.POST.get('call_stat')
    incoming_provider = request.POST.get('provider')
    outgoing_provider = request.POST.get('outgoing_provider')
    destination = request.POST.get('countryname')
    incoming_route = request.POST.get('incoming_ans_route') 
    outgoing_route = request.POST.get('outgoingANSrouteInput')

    current_date = datetime.now().strftime('%Y-%m-%d')
    current_time = datetime.now().strftime('%H:%M:%S') 

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        provider_id = request.GET.get('provider_id', None)
        if provider_id:
            try:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        SELECT RouteName, Description FROM btl_performance.route 
                        WHERE idPartner = %s
                    """, [provider_id])
                    filtered_routes = cursor.fetchall()
                    routes = [{'route_name': row[0], 'description': row[1]} for row in filtered_routes]
                outgoing_routes = routes
                return JsonResponse({'routes': routes})
            except Exception as e:
                return JsonResponse({'error': str(e)})
            
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT Code, Name FROM country
                """)
                countries = cursor.fetchall()
                country_data = [{'code': row[0], 'name': row[1]} for row in countries]
            return JsonResponse({'countries': country_data})
        except Exception as e:
            return JsonResponse({'error': str(e)})

    if request.method == 'POST':
        start_date = request.POST.get('start_date', '').strip()
        start_time = request.POST.get('start_time', '').strip()
        start_mili = '000000'

        end_date = request.POST.get('end_date', '').strip()
        end_time = request.POST.get('end_time', '').strip()
        end_mili = '999999'

        if start_date and start_time and end_date and end_time:
            start_datetime = f"{start_date} {start_time}.{start_mili}"
            end_datetime = f"{end_date} {end_time}.{end_mili}"
            try:
                start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
                end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

                start_day = start_datetime_obj.day
                end_day = end_datetime_obj.day

                start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
                end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

                if start_day > end_day:
                    table_names = [f"btl_performance.cdr_intout{str(i).zfill(2)}" for i in range(start_day, 32)]
                    table_names += [f"btl_performance.cdr_intout{str(i).zfill(2)}" for i in range(1, end_day + 1)]
                else:
                    table_names = [f"btl_performance.cdr_intout{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

                base_query = """
                SELECT ca.StartTime, ca.EndTime, ca.OriginatingCallingNumber, 
                    ca.OriginatingCalledNumber, partner_in.PartnerName AS InPartnerName, 
                    partner_out.PartnerName AS OutPartnerName, ca.DurationSec, ca.OriginatingIP, 
                    ca.TerminatingIP,  cn.Name, ca.IncomingRoute, ca.outgoingRoute, ca.EgressQ850CauseCodeValue,
                    ca.IngressReleaseCodeValue
                FROM {table} as ca
                LEFT JOIN btl_performance.partner AS partner_in ON ca.InPartnerId = partner_in.idPartner 
                RIGHT JOIN btl_performance.partner AS partner_out ON ca.OutPartnerId = partner_out.idPartner
                JOIN btl_performance.country AS cn ON ca.B_CountryCode = cn.Code
                WHERE ca.StartTime >= %s AND ca.StartTime <= %s
                """
                queries = []
                all_params = []

                for table in table_names:
                    query = base_query.format(table=table)
                    params = [start_datetime, end_datetime]

                    if call_statistic == '1':  
                        query += " AND ca.DurationSec > 0"
                    elif call_statistic == '2':  
                        query += " AND ca.DurationSec = 0"

                    if incoming_provider:
                        query += " AND partner_in.idPartner = %s"
                        params.append(incoming_provider)

                    if outgoing_provider:
                        query += " AND partner_out.idPartner = %s"
                        params.append(outgoing_provider)

                    if destination:
                        query += " AND B_CountryCode = %s"
                        params.append(destination)

                    if incoming_route:
                        query += " AND ca.IncomingRoute = %s"
                        params.append(incoming_route)
                    if outgoing_route:
                        query += " AND ca.OutgoingRoute = %s"
                        params.append(outgoing_route)

                    queries.append(query)
                    all_params.extend(params)
                
                union_query = " UNION ALL ".join(queries)

                # Add pagination
                limit = 20000
                offset = (current_page - 1) * limit
                final_query = f"""
                SELECT * FROM (
                    {union_query}
                ) AS combined_results
                LIMIT %s OFFSET %s
                """
                final_params = all_params + [limit, offset]

                with connection.cursor() as cursor:
                    cursor.execute(final_query, final_params)
                    results = cursor.fetchall()
                    count_query = f"SELECT COUNT(*) FROM ({union_query}) AS total_count"
                    cursor.execute(count_query, all_params)
                    total_records = cursor.fetchone()[0]

                results = [
                    {
                        'StartTime': row[0],
                        'EndTime': row[1],
                        'OriginatingCallingNumber': row[2],
                        'OriginatingCalledNumber': row[3],
                        'InPartnerName': row[4],  
                        'OutPartnerName': row[5],
                        'DurationSec': row[6],
                        'OriginatingIP': row[7],
                        'TerminatingIP': row[8],
                        'Country': row[9],
                        'IncomingRoute': row[10],   
                        'OutgoingRoute': row[11],
                        'EgressQ850CauseCodeValue': row[12],
                        'IngressReleaseCodeValue': row[13]                       
                    }
                    for row in results
                ]

                search_performed = True  # ✅ Only after processing is done

            except ValueError:
                error_message = "Invalid date/time format. Please enter valid dates and times."

        else:
            error_message = "Please provide both start and end date/time."

        return render(request, 'intout.html', {'results': results, 'error_message': error_message,
            'outgoing_routes': outgoing_routes,
            'start_date': start_date,
            'start_time': start_time,
            'end_date': end_date,
            'end_time': end_time,
            'call_stat': call_statistic,
            'provider': incoming_provider,
            'outgoing_provider': outgoing_provider,
            'countryname': destination,
            'incoming_ans_route': incoming_route,
            'outgoingANSrouteInput': outgoing_route,
            'current_page': current_page,
            'total_records': total_records,
            'search_performed': search_performed,})

    return render(request, 'intout.html', 
                  {'outgoing_routes': outgoing_routes, 'error_message': error_message,
                    'start_date': current_date, 
                    'start_time': current_time,
                    'end_date': current_date, 
                    'end_time': current_time,
                    'search_performed': search_performed,})

@login_required(login_url='login')
def SettingPage(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        old_password = data.get('old_password')
        new_password = data.get('new_password')
        new_password_confirm = data.get('new_password_confirm')
        errors = {}
        if new_password != new_password_confirm:
            errors['new_password_confirm_error'] = "New passwords do not match."
        user = request.user
        if not user.check_password(old_password):
            errors['old_password_error'] = "Previous password is incorrect."
        if errors:
            return JsonResponse({"success": False, "errors": errors})
        user.set_password(new_password)
        user.save()
        logout(request)
        return JsonResponse({"success": True})
    return render(request, 'settings.html', {'user': request.user})

@login_required(login_url='login')
def PerformancePage(request):
     return render(request, 'home.html', {'user': request.user})

@login_required(login_url='login')
def domperformancepartner(request):
    results = None 
    error_message = None
    search_performed = False    

    current_date = datetime.now().strftime('%Y-%m-%d')
    current_time = datetime.now().strftime('%H:%M:%S') 

    if request.method == 'POST':
        start_date = request.POST.get('start_date', '').strip()
        start_time = request.POST.get('start_time', '').strip()
        start_mili = '000000'

        end_date = request.POST.get('end_date', '').strip()
        end_time = request.POST.get('end_time', '').strip()
        end_mili = '999999'

        if start_date and start_time and end_date and end_time:
            start_datetime = f"{start_date} {start_time}.{start_mili}"
            end_datetime = f"{end_date} {end_time}.{end_mili}"
            try:
                start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
                end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

                start_day = start_datetime_obj.day
                end_day = end_datetime_obj.day

                start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
                end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

                if start_day > end_day:
                    table_names = [f"btl_performance.sum_dom{str(i).zfill(2)}" for i in range(start_day, 32)]
                    table_names += [f"btl_performance.sum_dom{str(i).zfill(2)}" for i in range(1, end_day + 1)]
                else:
                    table_names = [f"btl_performance.sum_dom{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

                incoming_provider = request.POST.get('provider')
                outgoing_provider = request.POST.get('outgoing_provider')
                time_segment = request.POST.get('Segment')

                if time_segment == '1': # Daily
                    sql_query = """SELECT DATE(s.StartTime) as Time,
                        ANY_VALUE(p1.PartnerName) as Incoming_Trunk, 
                        ANY_VALUE(p2.PartnerName) as Outgoing_Trunk,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100,2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        LEFT JOIN btl_performance.partner as p1 ON s.inPartnerid = p1.idPartner
                        RIGHT JOIN btl_performance.partner as p2 ON s.outPartnerid = p2.idPartner
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                elif time_segment == '2': # Hourly
                    sql_query = """SELECT DATE_FORMAT(s.StartTime, '%%Y-%%m-%%d %%H:00') as Time, 
                        ANY_VALUE(p1.PartnerName) as Incoming_Trunk, 
                        ANY_VALUE(p2.PartnerName) as Outgoing_Trunk,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100, 2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        LEFT JOIN btl_performance.partner as p1 ON s.inPartnerid = p1.idPartner
                        RIGHT JOIN btl_performance.partner as p2 ON s.outPartnerid = p2.idPartner
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                queries = []
                all_params = []

                for table in table_names:
                    query = sql_query.format(table=table)
                    params = [start_datetime, end_datetime]

                    if incoming_provider:
                        query += " AND p1.idPartner = %s"
                        params.append(incoming_provider)

                    if outgoing_provider:
                        query += " AND p2.idPartner = %s"
                        params.append(outgoing_provider)

                    query += " GROUP BY Time, Incoming_Trunk, Outgoing_Trunk"

                    queries.append(query)
                    all_params.extend(params)

                union_query = " UNION ALL ".join(queries)

                union_query += " ORDER BY Time, Incoming_Trunk, Outgoing_Trunk"

                with connection.cursor() as cursor:
                    cursor.execute(union_query, all_params)
                    results = cursor.fetchall()

                results = [
                    { 
                        "Time": row[0],
                        "In_TG": row[1],
                        "Out_TG": row[2],
                        "Duration_Min": row[3],
                        "Call_Attempts": row[4],
                        "Call_Alerts": row[5],
                        "Call_Answers": row[6],
                        "CSR": row[7],
                        "ASR": row[8],
                        "PDD": row[9],
                        "ACD": row[10]
                    }
                    for row in results
                ]

                search_performed = True  # ✅ Only after processing is done

            except ValueError:
                error_message = "Invalid date/time format. Please enter valid dates and times."

        else:
            error_message = "Please provide both start and end date/time."

        return render(request, 'dom_performance_partner.html', 
            {'results': results, 'error_message': error_message,
            'start_date': start_date,
            'start_time': start_time,
            'end_date': end_date,
            'end_time': end_time,
            'provider': incoming_provider,
            'outgoing_provider': outgoing_provider,
            'Segment': time_segment,
            'search_performed': search_performed,})

    return render(request, 'dom_performance_partner.html', 
                  {'error_message': error_message,
                    'start_date': current_date, 
                    'start_time': current_time,
                    'end_date': current_date, 
                    'end_time': current_time,
                    'search_performed': search_performed,})

@login_required(login_url='login')
def domperformanceip(request):
    results = None 
    error_message = None  
    outgoing_routes = []
    search_performed = False  

    current_date = datetime.now().strftime('%Y-%m-%d')
    current_time = datetime.now().strftime('%H:%M:%S') 

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        provider_id = request.GET.get('provider_id', None)
        if provider_id:
            try:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        SELECT RouteName, Description FROM btl_performance.route 
                        WHERE idPartner = %s
                    """, [provider_id])
                    filtered_routes = cursor.fetchall()
                    routes = [{'route_name': row[0], 'description': row[1]} for row in filtered_routes]
                outgoing_routes = routes
                return JsonResponse({'routes': routes})
            except Exception as e:
                return JsonResponse({'error': str(e)})

    if request.method == 'POST':
        start_date = request.POST.get('start_date', '').strip()
        start_time = request.POST.get('start_time', '').strip()
        start_mili = '000000'

        end_date = request.POST.get('end_date', '').strip()
        end_time = request.POST.get('end_time', '').strip()
        end_mili = '999999'

        if start_date and start_time and end_date and end_time:
            start_datetime = f"{start_date} {start_time}.{start_mili}"
            end_datetime = f"{end_date} {end_time}.{end_mili}"
            try:
                start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
                end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

                start_day = start_datetime_obj.day
                end_day = end_datetime_obj.day

                start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
                end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

                if start_day > end_day:
                    table_names = [f"btl_performance.sum_dom{str(i).zfill(2)}" for i in range(start_day, 32)]
                    table_names += [f"btl_performance.sum_dom{str(i).zfill(2)}" for i in range(1, end_day + 1)]
                else:
                    table_names = [f"btl_performance.sum_dom{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

                incoming_provider = request.POST.get('provider')
                outgoing_provider = request.POST.get('outgoing_provider')
                incoming_route = request.POST.get('incoming_ans_route') 
                outgoing_route = request.POST.get('outgoingANSrouteInput')
                time_segment = request.POST.get('Segment')

                if time_segment == '1': # Daily
                    sql_query = """SELECT DATE(s.StartTime) as Time,
                        ANY_VALUE(s.OriginatingIP) AS OriginatingIP, 
                        ANY_VALUE(s.TerminatingIP) AS TerminatingIP,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100, 2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                elif time_segment == '2': # Hourly
                    sql_query = """SELECT DATE_FORMAT(s.StartTime, '%%Y-%%m-%%d %%H:00') as Time, 
                        ANY_VALUE(s.OriginatingIP) AS OriginatingIP, 
                        ANY_VALUE(s.TerminatingIP) AS TerminatingIP,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100, 2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                queries = []
                all_params = []

                for table in table_names:
                    query = sql_query.format(table=table)
                    params = [start_datetime, end_datetime]

                    if incoming_route:
                        first_part_ip = incoming_route.split('-')[0]  
                        query += " AND s.OriginatingIP = %s"
                        params.append(first_part_ip)

                    if outgoing_route:
                        last_part_ip = outgoing_route.split('-')[0]  
                        query += " AND s.TerminatingIP = %s"
                        params.append(last_part_ip)

                    query += " GROUP BY Time, OriginatingIP, TerminatingIP"

                    queries.append(query)
                    all_params.extend(params)

                union_query = " UNION ALL ".join(queries)

                final_query = f"""
                    SELECT * FROM (
                        {union_query}
                    ) AS combined_results
                    ORDER BY Time, OriginatingIP, TerminatingIP
                """

                with connection.cursor() as cursor:
                    cursor.execute(final_query, all_params)
                    results = cursor.fetchall()

                results = [
                    { 
                        "Time": row[0],
                        "Originating_IP": row[1],
                        "Terminating_IP": row[2],
                        "Duration_Min": row[3],
                        "Call_Attempts": row[4],
                        "Call_Alerts": row[5],
                        "Call_Answers": row[6],
                        "CSR": row[7],
                        "ASR": row[8],
                        "PDD": row[9],
                        "ACD": row[10]
                    }
                    for row in results
                ]

                search_performed = True  # ✅ Only after processing is done

            except ValueError:
                error_message = "Invalid date/time format. Please enter valid dates and times."

        else:
            error_message = "Please provide both start and end date/time."

        return render(request, 'dom_performance_ip.html', 
            {'results': results, 'error_message': error_message,
            'outgoing_routes': outgoing_routes,
            'start_date': start_date,
            'start_time': start_time,
            'end_date': end_date,
            'end_time': end_time,
            'provider': incoming_provider,
            'outgoing_provider': outgoing_provider,
            'Segment': time_segment,
            'search_performed': search_performed,})

    return render(request, 'dom_performance_ip.html', 
                  {'error_message': error_message,
                   'outgoing_routes': outgoing_routes,
                    'start_date': current_date, 
                    'start_time': current_time,
                    'end_date': current_date, 
                    'end_time': current_time,
                    'search_performed': search_performed,})

@login_required(login_url='login')
def intincperformancepartner(request):
    results = None 
    error_message = None
    search_performed = False    

    current_date = datetime.now().strftime('%Y-%m-%d')
    current_time = datetime.now().strftime('%H:%M:%S') 

    if request.method == 'POST':
        start_date = request.POST.get('start_date', '').strip()
        start_time = request.POST.get('start_time', '').strip()
        start_mili = '000000'

        end_date = request.POST.get('end_date', '').strip()
        end_time = request.POST.get('end_time', '').strip()
        end_mili = '999999'

        if start_date and start_time and end_date and end_time:
            start_datetime = f"{start_date} {start_time}.{start_mili}"
            end_datetime = f"{end_date} {end_time}.{end_mili}"
            try:
                start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
                end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

                start_day = start_datetime_obj.day
                end_day = end_datetime_obj.day

                start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
                end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

                if start_day > end_day:
                    table_names = [f"btl_performance.sum_intinc{str(i).zfill(2)}" for i in range(start_day, 32)]
                    table_names += [f"btl_performance.sum_intinc{str(i).zfill(2)}" for i in range(1, end_day + 1)]
                else:
                    table_names = [f"btl_performance.sum_intinc{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

                incoming_provider = request.POST.get('provider')
                outgoing_provider = request.POST.get('outgoing_provider')
                time_segment = request.POST.get('Segment')

                if time_segment == '1': # Daily
                    sql_query = """SELECT DATE(s.StartTime) as Time,
                        ANY_VALUE(p1.PartnerName) as Incoming_Trunk, 
                        ANY_VALUE(p2.PartnerName) as Outgoing_Trunk,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100,2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        LEFT JOIN btl_performance.partner as p1 ON s.inPartnerid = p1.idPartner
                        RIGHT JOIN btl_performance.partner as p2 ON s.outPartnerid = p2.idPartner
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                elif time_segment == '2': # Hourly
                    sql_query = """SELECT DATE_FORMAT(s.StartTime, '%%Y-%%m-%%d %%H:00') as Time, 
                        ANY_VALUE(p1.PartnerName) as Incoming_Trunk, 
                        ANY_VALUE(p2.PartnerName) as Outgoing_Trunk,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100,2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        LEFT JOIN btl_performance.partner as p1 ON s.inPartnerid = p1.idPartner
                        RIGHT JOIN btl_performance.partner as p2 ON s.outPartnerid = p2.idPartner
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                queries = []
                all_params = []

                for table in table_names:
                    query = sql_query.format(table=table)
                    params = [start_datetime, end_datetime]

                    if incoming_provider:
                        query += " AND p1.idPartner = %s"
                        params.append(incoming_provider)

                    if outgoing_provider:
                        query += " AND p2.idPartner = %s"
                        params.append(outgoing_provider)

                    query += " GROUP BY Time, Incoming_Trunk, Outgoing_Trunk"

                    queries.append(query)
                    all_params.extend(params)

                union_query = " UNION ALL ".join(queries)

                union_query += " ORDER BY Time, Incoming_Trunk, Outgoing_Trunk"

                with connection.cursor() as cursor:
                    cursor.execute(union_query, all_params)
                    results = cursor.fetchall()

                results = [
                    { 
                        "Time": row[0],
                        "In_TG": row[1],
                        "Out_TG": row[2],
                        "Duration_Min": row[3],
                        "Call_Attempts": row[4],
                        "Call_Alerts": row[5],
                        "Call_Answers": row[6],
                        "CSR": row[7],
                        "ASR": row[8],
                        "PDD": row[9],
                        "ACD": row[10]
                    }
                    for row in results
                ]

                search_performed = True  # ✅ Only after processing is done

            except ValueError:
                error_message = "Invalid date/time format. Please enter valid dates and times."

        else:
            error_message = "Please provide both start and end date/time."

        return render(request, 'intinc_performance_partner.html', 
            {'results': results, 'error_message': error_message,
            'start_date': start_date,
            'start_time': start_time,
            'end_date': end_date,
            'end_time': end_time,
            'provider': incoming_provider,
            'outgoing_provider': outgoing_provider,
            'Segment': time_segment,
            'search_performed': search_performed,})

    return render(request, 'intinc_performance_partner.html', 
                  {'error_message': error_message,
                    'start_date': current_date, 
                    'start_time': current_time,
                    'end_date': current_date, 
                    'end_time': current_time,
                    'search_performed': search_performed,})

@login_required(login_url='login')
def intincperformanceip(request):
    results = None 
    error_message = None  
    outgoing_routes = [] 
    search_performed = False 

    current_date = datetime.now().strftime('%Y-%m-%d')
    current_time = datetime.now().strftime('%H:%M:%S') 

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        provider_id = request.GET.get('provider_id', None)
        if provider_id:
            try:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        SELECT RouteName, Description FROM btl_performance.route 
                        WHERE idPartner = %s
                    """, [provider_id])
                    filtered_routes = cursor.fetchall()
                    routes = [{'route_name': row[0], 'description': row[1]} for row in filtered_routes]
                outgoing_routes = routes
                return JsonResponse({'routes': routes})
            except Exception as e:
                return JsonResponse({'error': str(e)})

    if request.method == 'POST':
        start_date = request.POST.get('start_date', '').strip()
        start_time = request.POST.get('start_time', '').strip()
        start_mili = '000000'

        end_date = request.POST.get('end_date', '').strip()
        end_time = request.POST.get('end_time', '').strip()
        end_mili = '999999'

        if start_date and start_time and end_date and end_time:
            start_datetime = f"{start_date} {start_time}.{start_mili}"
            end_datetime = f"{end_date} {end_time}.{end_mili}"
            try:
                start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
                end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

                start_day = start_datetime_obj.day
                end_day = end_datetime_obj.day

                start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
                end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

                if start_day > end_day:
                    table_names = [f"btl_performance.sum_intinc{str(i).zfill(2)}" for i in range(start_day, 32)]
                    table_names += [f"btl_performance.sum_intinc{str(i).zfill(2)}" for i in range(1, end_day + 1)]
                else:
                    table_names = [f"btl_performance.sum_intinc{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

                incoming_provider = request.POST.get('provider')
                outgoing_provider = request.POST.get('outgoing_provider')
                incoming_route = request.POST.get('incoming_ans_route') 
                outgoing_route = request.POST.get('outgoingANSrouteInput')
                time_segment = request.POST.get('Segment')

                if time_segment == '1': # Daily
                    sql_query = """SELECT DATE(s.StartTime) as Time,
                        ANY_VALUE(s.OriginatingIP) AS OriginatingIP, 
                        ANY_VALUE(s.TerminatingIP) AS TerminatingIP,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100, 2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                elif time_segment == '2': # Hourly
                    sql_query = """SELECT DATE_FORMAT(s.StartTime, '%%Y-%%m-%%d %%H:00') as Time, 
                        ANY_VALUE(s.OriginatingIP) AS OriginatingIP, 
                        ANY_VALUE(s.TerminatingIP) AS TerminatingIP,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100, 2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                queries = []
                all_params = []

                for table in table_names:
                    query = sql_query.format(table=table)
                    params = [start_datetime, end_datetime]

                    if incoming_route:
                        first_part_ip = incoming_route.split('-')[0]  
                        query += " AND s.OriginatingIP = %s"
                        params.append(first_part_ip)

                    if outgoing_route:
                        last_part_ip = outgoing_route.split('-')[0]  
                        query += " AND s.TerminatingIP = %s"
                        params.append(last_part_ip)

                    query += " GROUP BY Time, OriginatingIP, TerminatingIP"

                    queries.append(query)
                    all_params.extend(params)

                union_query = " UNION ALL ".join(queries)

                final_query = f"""
                    SELECT * FROM (
                        {union_query}
                    ) AS combined_results
                    ORDER BY Time, OriginatingIP, TerminatingIP
                """

                with connection.cursor() as cursor:
                    cursor.execute(final_query, all_params)
                    results = cursor.fetchall()

                results = [
                    { 
                        "Time": row[0],
                        "Originating_IP": row[1],
                        "Terminating_IP": row[2],
                        "Duration_Min": row[3],
                        "Call_Attempts": row[4],
                        "Call_Alerts": row[5],
                        "Call_Answers": row[6],
                        "CSR": row[7],
                        "ASR": row[8],
                        "PDD": row[9],
                        "ACD": row[10]
                    }
                    for row in results
                ]

                search_performed = True  # ✅ Only after processing is done

            except ValueError:
                error_message = "Invalid date/time format. Please enter valid dates and times."

        else:
            error_message = "Please provide both start and end date/time."

        return render(request, 'intinc_performance_ip.html', 
            {'results': results, 'error_message': error_message,
            'outgoing_routes': outgoing_routes,
            'start_date': start_date,
            'start_time': start_time,
            'end_date': end_date,
            'end_time': end_time,
            'provider': incoming_provider,
            'outgoing_provider': outgoing_provider,
            'Segment': time_segment,
            'search_performed': search_performed,})

    return render(request, 'intinc_performance_ip.html', 
                  {'error_message': error_message,
                   'outgoing_routes': outgoing_routes,
                    'start_date': current_date, 
                    'start_time': current_time,
                    'end_date': current_date, 
                    'end_time': current_time,
                    'search_performed': search_performed,})

@login_required(login_url='login')
def intoutperformancepartner(request):
    results = None 
    error_message = None 
    search_performed = False   

    current_date = datetime.now().strftime('%Y-%m-%d')
    current_time = datetime.now().strftime('%H:%M:%S') 

    if request.method == 'POST':
        start_date = request.POST.get('start_date', '').strip()
        start_time = request.POST.get('start_time', '').strip()
        start_mili = '000000'

        end_date = request.POST.get('end_date', '').strip()
        end_time = request.POST.get('end_time', '').strip()
        end_mili = '999999'

        if start_date and start_time and end_date and end_time:
            start_datetime = f"{start_date} {start_time}.{start_mili}"
            end_datetime = f"{end_date} {end_time}.{end_mili}"
            try:
                start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
                end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

                start_day = start_datetime_obj.day
                end_day = end_datetime_obj.day

                start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
                end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

                if start_day > end_day:
                    table_names = [f"btl_performance.sum_intout{str(i).zfill(2)}" for i in range(start_day, 32)]
                    table_names += [f"btl_performance.sum_intout{str(i).zfill(2)}" for i in range(1, end_day + 1)]
                else:
                    table_names = [f"btl_performance.sum_intout{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

                incoming_provider = request.POST.get('provider')
                outgoing_provider = request.POST.get('outgoing_provider')
                time_segment = request.POST.get('Segment')

                if time_segment == '1': # Daily
                    sql_query = """SELECT DATE(s.StartTime) as Time,
                        ANY_VALUE(p1.PartnerName) as Incoming_Trunk, 
                        ANY_VALUE(p2.PartnerName) as Outgoing_Trunk,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100,2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        LEFT JOIN btl_performance.partner as p1 ON s.inPartnerid = p1.idPartner
                        RIGHT JOIN btl_performance.partner as p2 ON s.outPartnerid = p2.idPartner
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                elif time_segment == '2': # Hourly
                    sql_query = """SELECT DATE_FORMAT(s.StartTime, '%%Y-%%m-%%d %%H:00') as Time, 
                        ANY_VALUE(p1.PartnerName) as Incoming_Trunk, 
                        ANY_VALUE(p2.PartnerName) as Outgoing_Trunk,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100,2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        LEFT JOIN btl_performance.partner as p1 ON s.inPartnerid = p1.idPartner
                        RIGHT JOIN btl_performance.partner as p2 ON s.outPartnerid = p2.idPartner
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                queries = []
                all_params = []

                for table in table_names:
                    query = sql_query.format(table=table)
                    params = [start_datetime, end_datetime]

                    if incoming_provider:
                        query += " AND p1.idPartner = %s"
                        params.append(incoming_provider)

                    if outgoing_provider:
                        query += " AND p2.idPartner = %s"
                        params.append(outgoing_provider)

                    query += " GROUP BY Time, Incoming_Trunk, Outgoing_Trunk"

                    queries.append(query)
                    all_params.extend(params)

                union_query = " UNION ALL ".join(queries)

                union_query += " ORDER BY Time, Incoming_Trunk, Outgoing_Trunk"

                with connection.cursor() as cursor:
                    cursor.execute(union_query, all_params)
                    results = cursor.fetchall()

                results = [
                    { 
                        "Time": row[0],
                        "In_TG": row[1],
                        "Out_TG": row[2],
                        "Duration_Min": row[3],
                        "Call_Attempts": row[4],
                        "Call_Alerts": row[5],
                        "Call_Answers": row[6],
                        "CSR": row[7],
                        "ASR": row[8],
                        "PDD": row[9],
                        "ACD": row[10]
                    }
                    for row in results
                ]

                search_performed = True  # ✅ Only after processing is done

            except ValueError:
                error_message = "Invalid date/time format. Please enter valid dates and times."

        else:
            error_message = "Please provide both start and end date/time."

        return render(request, 'intout_performance_partner.html', 
            {'results': results, 'error_message': error_message,
            'start_date': start_date,
            'start_time': start_time,
            'end_date': end_date,
            'end_time': end_time,
            'provider': incoming_provider,
            'outgoing_provider': outgoing_provider,
            'Segment': time_segment,
            'search_performed': search_performed,})

    return render(request, 'intout_performance_partner.html', 
                  {'error_message': error_message,
                    'start_date': current_date, 
                    'start_time': current_time,
                    'end_date': current_date, 
                    'end_time': current_time,
                    'search_performed': search_performed,})

@login_required(login_url='login')
def intoutperformanceip(request):
    results = None 
    error_message = None  
    outgoing_routes = [] 
    search_performed = False 

    current_date = datetime.now().strftime('%Y-%m-%d')
    current_time = datetime.now().strftime('%H:%M:%S') 

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        provider_id = request.GET.get('provider_id', None)
        if provider_id:
            try:
                with connection.cursor() as cursor:
                    cursor.execute("""
                        SELECT RouteName, Description FROM btl_performance.route 
                        WHERE idPartner = %s
                    """, [provider_id])
                    filtered_routes = cursor.fetchall()
                    routes = [{'route_name': row[0], 'description': row[1]} for row in filtered_routes]
                outgoing_routes = routes
                return JsonResponse({'routes': routes})
            except Exception as e:
                return JsonResponse({'error': str(e)})

    if request.method == 'POST':
        start_date = request.POST.get('start_date', '').strip()
        start_time = request.POST.get('start_time', '').strip()
        start_mili = '000000'

        end_date = request.POST.get('end_date', '').strip()
        end_time = request.POST.get('end_time', '').strip()
        end_mili = '999999'

        if start_date and start_time and end_date and end_time:
            start_datetime = f"{start_date} {start_time}.{start_mili}"
            end_datetime = f"{end_date} {end_time}.{end_mili}"
            try:
                start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
                end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

                start_day = start_datetime_obj.day
                end_day = end_datetime_obj.day

                start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
                end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

                if start_day > end_day:
                    table_names = [f"btl_performance.sum_intout{str(i).zfill(2)}" for i in range(start_day, 32)]
                    table_names += [f"btl_performance.sum_intout{str(i).zfill(2)}" for i in range(1, end_day + 1)]
                else:
                    table_names = [f"btl_performance.sum_intout{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

                incoming_provider = request.POST.get('provider')
                outgoing_provider = request.POST.get('outgoing_provider')
                incoming_route = request.POST.get('incoming_ans_route') 
                outgoing_route = request.POST.get('outgoingANSrouteInput')
                time_segment = request.POST.get('Segment')

                if time_segment == '1': # Daily
                    sql_query = """SELECT DATE(s.StartTime) as Time,
                        ANY_VALUE(s.OriginatingIP) AS OriginatingIP, 
                        ANY_VALUE(s.TerminatingIP) AS TerminatingIP,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100, 2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                elif time_segment == '2': # Hourly
                    sql_query = """SELECT DATE_FORMAT(s.StartTime, '%%Y-%%m-%%d %%H:00') as Time, 
                        ANY_VALUE(s.OriginatingIP) AS OriginatingIP, 
                        ANY_VALUE(s.TerminatingIP) AS TerminatingIP,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100, 2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                queries = []
                all_params = []

                for table in table_names:
                    query = sql_query.format(table=table)
                    params = [start_datetime, end_datetime]

                    if incoming_route:
                        first_part_ip = incoming_route.split('-')[0]  
                        query += " AND s.OriginatingIP = %s"
                        params.append(first_part_ip)

                    if outgoing_route:
                        last_part_ip = outgoing_route.split('-')[0]  
                        query += " AND s.TerminatingIP = %s"
                        params.append(last_part_ip)

                    query += " GROUP BY Time, OriginatingIP, TerminatingIP"

                    queries.append(query)
                    all_params.extend(params)

                union_query = " UNION ALL ".join(queries)

                final_query = f"""
                    SELECT * FROM (
                        {union_query}
                    ) AS combined_results
                    ORDER BY Time, OriginatingIP, TerminatingIP
                """

                with connection.cursor() as cursor:
                    cursor.execute(final_query, all_params)
                    results = cursor.fetchall()

                results = [
                    { 
                        "Time": row[0],
                        "Originating_IP": row[1],
                        "Terminating_IP": row[2],
                        "Duration_Min": row[3],
                        "Call_Attempts": row[4],
                        "Call_Alerts": row[5],
                        "Call_Answers": row[6],
                        "CSR": row[7],
                        "ASR": row[8],
                        "PDD": row[9],
                        "ACD": row[10]
                    }
                    for row in results
                ]

                search_performed = True  # ✅ Only after processing is done

            except ValueError:
                error_message = "Invalid date/time format. Please enter valid dates and times."

        else:
            error_message = "Please provide both start and end date/time."

        return render(request, 'intout_performance_ip.html', 
            {'results': results, 'error_message': error_message,
            'outgoing_routes': outgoing_routes,
            'start_date': start_date,
            'start_time': start_time,
            'end_date': end_date,
            'end_time': end_time,
            'provider': incoming_provider,
            'outgoing_provider': outgoing_provider,
            'Segment': time_segment,
            'search_performed': search_performed,})

    return render(request, 'intout_performance_ip.html', 
                  {'error_message': error_message,
                   'outgoing_routes': outgoing_routes,
                    'start_date': current_date, 
                    'start_time': current_time,
                    'end_date': current_date, 
                    'end_time': current_time,
                    'search_performed': search_performed,})

@login_required(login_url='login')
def countrywiseperformance(request):
    results = None 
    error_message = None
    search_performed = False    

    current_date = datetime.now().strftime('%Y-%m-%d')
    current_time = datetime.now().strftime('%H:%M:%S') 

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT Code, Name FROM country
                """)
                countries = cursor.fetchall()
                country_data = [{'code': row[0], 'name': row[1]} for row in countries]
            return JsonResponse({'countries': country_data})
        except Exception as e:
            return JsonResponse({'error': str(e)})

    if request.method == 'POST':
        start_date = request.POST.get('start_date', '').strip()
        start_time = request.POST.get('start_time', '').strip()
        start_mili = '000000'

        end_date = request.POST.get('end_date', '').strip()
        end_time = request.POST.get('end_time', '').strip()
        end_mili = '999999'

        if start_date and start_time and end_date and end_time:
            start_datetime = f"{start_date} {start_time}.{start_mili}"
            end_datetime = f"{end_date} {end_time}.{end_mili}"
            try:
                start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
                end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

                start_day = start_datetime_obj.day
                end_day = end_datetime_obj.day

                start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
                end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

                if start_day > end_day:
                    table_names = [f"btl_performance.sum_intout{str(i).zfill(2)}" for i in range(start_day, 32)]
                    table_names += [f"btl_performance.sum_intout{str(i).zfill(2)}" for i in range(1, end_day + 1)]
                else:
                    table_names = [f"btl_performance.sum_intout{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

                incoming_provider = request.POST.get('provider')
                outgoing_provider = request.POST.get('outgoing_provider')
                time_segment = request.POST.get('Segment')
                destination = request.POST.get('countryname')

                if time_segment == '1': # Daily
                    sql_query = """SELECT DATE(s.StartTime) as Time, 
                        ANY_VALUE(cn.Name) as Country ,
                        ANY_VALUE(p1.PartnerName) as Incoming_Trunk, 
                        ANY_VALUE(p2.PartnerName) as Outgoing_Trunk,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100,2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        LEFT JOIN btl_performance.partner as p1 ON s.inPartnerid = p1.idPartner
                        RIGHT JOIN btl_performance.partner as p2 ON s.outPartnerid = p2.idPartner
                        LEFT JOIN btl_performance.country as cn ON s.CountryCode = cn.Code
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                elif time_segment == '2': # Hourly
                    sql_query = """SELECT DATE_FORMAT(s.StartTime, '%%Y-%%m-%%d %%H:00') as Time, 
                        ANY_VALUE(cn.Name) as Country ,
                        ANY_VALUE(p1.PartnerName) as Incoming_Trunk, 
                        ANY_VALUE(p2.PartnerName) as Outgoing_Trunk,
                        ROUND(SUM(s.DurationSec/60), 2) as Duration_Min, 
                        FORMAT(COUNT(s.SeqNum), 0) as Call_Attemps,
                        FORMAT(SUM(CASE WHEN s.CauseCode<500 THEN 1 ELSE 0 END), 0) as Call_Allerts,
                        FORMAT(SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 0) as Call_Answers,
                        ROUND(SUM(s.CSSR)/COUNT(s.SeqNum)*100, 2) as CSR, 
                        ROUND(SUM(s.ASR)/COUNT(s.SeqNum)*100,2) as ASR, 
                        ROUND(SUM(s.PDD) / COUNT(CASE WHEN s.PDD IS NOT NULL THEN s.SeqNum END), 2) AS PDD,
                        ROUND(SUM(s.ACDMin)/SUM(CASE WHEN s.DurationSec!=0 THEN 1 ELSE 0 END), 2) as ACD
                        FROM {table} as s
                        LEFT JOIN btl_performance.partner as p1 ON s.inPartnerid = p1.idPartner
                        RIGHT JOIN btl_performance.partner as p2 ON s.outPartnerid = p2.idPartner
                        LEFT JOIN btl_performance.country as cn ON s.CountryCode = cn.Code
                        WHERE s.StartTime >= %s AND s.StartTime <= %s
                    """
                queries = []
                all_params = []

                for table in table_names:
                    query = sql_query.format(table=table)
                    params = [start_datetime, end_datetime]

                    if incoming_provider:
                        query += " AND p1.idPartner = %s"
                        params.append(incoming_provider)

                    if outgoing_provider:
                        query += " AND p2.idPartner = %s"
                        params.append(outgoing_provider)
                    
                    if destination:
                        query += " AND cn.Code = %s"
                        params.append(destination)

                    query += " GROUP BY Time, Country, Incoming_Trunk, Outgoing_Trunk"

                    queries.append(query)
                    all_params.extend(params)

                union_query = " UNION ALL ".join(queries)

                union_query += " ORDER BY Time, Country, Incoming_Trunk, Outgoing_Trunk"

                with connection.cursor() as cursor:
                    cursor.execute(union_query, all_params)
                    results = cursor.fetchall()

                results = [
                    { 
                        "Time": row[0],
                        "Country": row[1],
                        "In_TG": row[2],
                        "Out_TG": row[3],
                        "Duration_Min": row[4],
                        "Call_Attempts": row[5],
                        "Call_Alerts": row[6],
                        "Call_Answers": row[7],
                        "CSR": row[8],
                        "ASR": row[9],
                        "PDD": row[10],
                        "ACD": row[11]
                    }
                    for row in results
                ]

                search_performed = True  # ✅ Only after processing is done

            except ValueError:
                error_message = "Invalid date/time format. Please enter valid dates and times."

        else:
            error_message = "Please provide both start and end date/time."

        return render(request, 'countrywise.html', 
            {'results': results, 'error_message': error_message,
            'start_date': start_date,
            'start_time': start_time,
            'end_date': end_date,
            'end_time': end_time,
            'provider': incoming_provider,
            'outgoing_provider': outgoing_provider,
            'Segment': time_segment,
            'search_performed': search_performed,})

    return render(request, 'countrywise.html', 
                  {'error_message': error_message,
                    'start_date': current_date, 
                    'start_time': current_time,
                    'end_date': current_date, 
                    'end_time': current_time,
                    'search_performed': search_performed,})

def export_domestic(request):
    start_date = request.GET.get('start_date')
    start_time = request.GET.get('start_time', '00:00:00')
    end_date = request.GET.get('end_date')
    end_time = request.GET.get('end_time', '23:59:59')
    call_statistic = request.GET.get('call_stat')
    incoming_provider = request.GET.get('provider')
    outgoing_provider = request.GET.get('outgoing_provider')
    incoming_route = request.GET.get('incoming_ans_route')
    outgoing_route = request.GET.get('outgoingANSrouteInput')
    filename = request.GET.get('filename', 'domestic_export')
    export_format = request.GET.get('format', 'csv').lower()

    try:
        # Convert to datetime objects
        start_datetime = f"{start_date} {start_time}.000000"
        end_datetime = f"{end_date} {end_time}.999999"
        
        start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
        end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

        # Convert to UTC
        start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
        end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

        # Determine which tables to query based on date range
        start_day = start_datetime_obj.day
        end_day = end_datetime_obj.day

        if start_day > end_day:
            table_names = [f"btl_performance.cdr_dom{str(i).zfill(2)}" for i in range(start_day, 32)]
            table_names += [f"btl_performance.cdr_dom{str(i).zfill(2)}" for i in range(1, end_day + 1)]
        else:
            table_names = [f"btl_performance.cdr_dom{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

        base_query = """
        SELECT ca.StartTime, ca.EndTime, ca.OriginatingCallingNumber, 
            ca.OriginatingCalledNumber, ca.OriginatingIP, 
            ca.TerminatingIP, ca.DurationSec, ca.EgressQ850CauseCodeValue,
            ca.IngressReleaseCodeValue, 
            ca.IncomingRoute, ca.OutgoingRoute,
            partner_in.PartnerName AS InPartnerName, 
            partner_out.PartnerName AS OutPartnerName
        FROM {table} AS ca 
        LEFT JOIN btl_performance.partner AS partner_in ON ca.InPartnerId = partner_in.idPartner 
        RIGHT JOIN btl_performance.partner AS partner_out ON ca.OutPartnerId = partner_out.idPartner
        WHERE ca.StartTime >= %s AND ca.StartTime <= %s
        """

        where_clauses = []
        params = [start_datetime, end_datetime]

        if call_statistic == '1':  
            where_clauses.append("ca.DurationSec > 0")
        elif call_statistic == '2':  
            where_clauses.append("ca.DurationSec = 0")

        if incoming_provider:
            where_clauses.append("partner_in.idPartner = %s")
            params.append(incoming_provider)

        if outgoing_provider:
            where_clauses.append("partner_out.idPartner = %s")
            params.append(outgoing_provider)

        if incoming_route:
            where_clauses.append("ca.IncomingRoute = %s")
            params.append(incoming_route)
        if outgoing_route:
            where_clauses.append("ca.OutgoingRoute = %s")
            params.append(outgoing_route)

        queries = []
        for table in table_names:
            query = base_query.format(table=table)
            if where_clauses:
                query += " AND " + " AND ".join(where_clauses)
            queries.append(query)

        union_query = " UNION ALL ".join(queries)

        with connection.cursor() as cursor:
            count_query = f"SELECT COUNT(*) FROM ({union_query}) AS total_count"
            cursor.execute(count_query, params)

        if export_format == 'xlsx':
            try:
                from openpyxl import Workbook
                response = HttpResponse(
                    content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    headers={'Content-Disposition': f'attachment; filename="{filename}.xlsx"'},
                )
                
                wb = Workbook()
                ws = wb.active
                ws.title = "Domestic"
                
                # Write headers
                headers = [
                    'Start Time', 'End Time', 'A Party', 'B Party', 'In Partner',
                    'Out Partner', 'Duration (Sec)', 'Originating IP', 'Terminating IP',
                    'Incoming Route', 'Outgoing Route', 'Cause Code Eg', 'Cause Code In'
                ]
                ws.append(headers)
                
                # Stream data
                
                with connection.cursor() as cursor:
                    cursor.execute(union_query, params)
                    
                    while True:
                        batch = cursor.fetchmany(20000)
                        if not batch:
                            break
                        for row in batch:
                            ws.append([
                                row[0].strftime('%Y-%m-%d %H:%M:%S') if row[0] else '',
                                row[1].strftime('%Y-%m-%d %H:%M:%S') if row[1] else '',
                                row[2], row[3], row[11], row[12], row[6],
                                row[4], row[5], row[9], row[10], row[7], row[8]
                            ])
                
                wb.save(response)
                return response
                
            except ImportError:
                # Fallback to CSV if openpyxl not available
                export_format = 'csv'

        # Default to CSV export
        response = HttpResponse(
            content_type='text/csv',
            headers={'Content-Disposition': f'attachment; filename="{filename}.csv"'},
        )

        writer = csv.writer(response)
        
        # Write header
        writer.writerow([
            'Start Time', 'End Time', 'A Party', 'B Party', 'In Partner',
            'Out Partner', 'Duration (Sec)', 'Originating IP', 'Terminating IP',
            'Incoming Route', 'Outgoing Route', 'Cause Code Eg', 'Cause Code In'
        ])

        # Execute query and stream results
        with connection.cursor() as cursor:
            cursor.execute(union_query, params)
            
            # Fetch in chunks to handle large datasets
            while True:
                batch = cursor.fetchmany(20000)
                if not batch:
                    break
                for row in batch:
                    writer.writerow([
                        row[0].strftime('%Y-%m-%d %H:%M:%S') if row[0] else '',
                        row[1].strftime('%Y-%m-%d %H:%M:%S') if row[1] else '',
                        row[2], row[3], row[11], row[12], row[6],
                        row[4], row[5], row[9], row[10], row[7], row[8]
                    ])

        return response

    except Exception as e:
        return HttpResponse(f"Error generating export: {str(e)}", status=500)

def export_intinc(request):
    start_date = request.GET.get('start_date')
    start_time = request.GET.get('start_time', '00:00:00')
    end_date = request.GET.get('end_date')
    end_time = request.GET.get('end_time', '23:59:59')
    call_statistic = request.GET.get('call_stat')
    incoming_provider = request.GET.get('provider')
    outgoing_provider = request.GET.get('outgoing_provider')
    incoming_route = request.GET.get('incoming_ans_route')
    outgoing_route = request.GET.get('outgoingANSrouteInput')
    filename = request.GET.get('filename', 'domestic_export')
    export_format = request.GET.get('format', 'csv').lower()

    try:
        # Convert to datetime objects
        start_datetime = f"{start_date} {start_time}.000000"
        end_datetime = f"{end_date} {end_time}.999999"
        
        start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
        end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

        # Convert to UTC
        start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
        end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

        # Determine which tables to query based on date range
        start_day = start_datetime_obj.day
        end_day = end_datetime_obj.day

        if start_day > end_day:
            table_names = [f"btl_performance.cdr_intinc{str(i).zfill(2)}" for i in range(start_day, 32)]
            table_names += [f"btl_performance.cdr_intinc{str(i).zfill(2)}" for i in range(1, end_day + 1)]
        else:
            table_names = [f"btl_performance.cdr_intinc{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

        base_query = """
        SELECT ca.StartTime, ca.EndTime, ca.OriginatingCallingNumber, 
            ca.OriginatingCalledNumber, ca.OriginatingIP, 
            ca.TerminatingIP, ca.DurationSec, ca.EgressQ850CauseCodeValue,
            ca.IngressReleaseCodeValue, 
            ca.IncomingRoute, ca.OutgoingRoute,
            partner_in.PartnerName AS InPartnerName, 
            partner_out.PartnerName AS OutPartnerName
        FROM {table} AS ca 
        LEFT JOIN btl_performance.partner AS partner_in ON ca.InPartnerId = partner_in.idPartner 
        RIGHT JOIN btl_performance.partner AS partner_out ON ca.OutPartnerId = partner_out.idPartner
        WHERE ca.StartTime >= %s AND ca.StartTime <= %s
        """

        where_clauses = []
        params = [start_datetime, end_datetime]

        if call_statistic == '1':  
            where_clauses.append("ca.DurationSec > 0")
        elif call_statistic == '2':  
            where_clauses.append("ca.DurationSec = 0")

        if incoming_provider:
            where_clauses.append("partner_in.idPartner = %s")
            params.append(incoming_provider)

        if outgoing_provider:
            where_clauses.append("partner_out.idPartner = %s")
            params.append(outgoing_provider)

        if incoming_route:
            where_clauses.append("ca.IncomingRoute = %s")
            params.append(incoming_route)
        if outgoing_route:
            where_clauses.append("ca.OutgoingRoute = %s")
            params.append(outgoing_route)

        queries = []
        for table in table_names:
            query = base_query.format(table=table)
            if where_clauses:
                query += " AND " + " AND ".join(where_clauses)
            queries.append(query)

        union_query = " UNION ALL ".join(queries)

        with connection.cursor() as cursor:
            count_query = f"SELECT COUNT(*) FROM ({union_query}) AS total_count"
            cursor.execute(count_query, params)

        if export_format == 'xlsx':
            try:
                from openpyxl import Workbook
                response = HttpResponse(
                    content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    headers={'Content-Disposition': f'attachment; filename="{filename}.xlsx"'},
                )
                
                wb = Workbook()
                ws = wb.active
                ws.title = "IntInc"
                
                # Write headers
                headers = [
                    'Start Time', 'End Time', 'A Party', 'B Party', 'In Partner',
                    'Out Partner', 'Duration (Sec)', 'Originating IP', 'Terminating IP',
                    'Incoming Route', 'Outgoing Route', 'Cause Code Eg', 'Cause Code In'
                ]
                ws.append(headers)
                
                # Stream data
                
                with connection.cursor() as cursor:
                    cursor.execute(union_query, params)
                    
                    while True:
                        batch = cursor.fetchmany(20000)
                        if not batch:
                            break
                        for row in batch:
                            ws.append([
                                row[0].strftime('%Y-%m-%d %H:%M:%S') if row[0] else '',
                                row[1].strftime('%Y-%m-%d %H:%M:%S') if row[1] else '',
                                row[2], row[3], row[11], row[12], row[6],
                                row[4], row[5], row[9], row[10], row[7], row[8]
                            ])
                
                wb.save(response)
                return response
                
            except ImportError:
                # Fallback to CSV if openpyxl not available
                export_format = 'csv'

        # Default to CSV export
        response = HttpResponse(
            content_type='text/csv',
            headers={'Content-Disposition': f'attachment; filename="{filename}.csv"'},
        )

        writer = csv.writer(response)
        
        # Write header
        writer.writerow([
            'Start Time', 'End Time', 'A Party', 'B Party', 'In Partner',
            'Out Partner', 'Duration (Sec)', 'Originating IP', 'Terminating IP',
            'Incoming Route', 'Outgoing Route', 'Cause Code Eg', 'Cause Code In'
        ])

        # Execute query and stream results
        with connection.cursor() as cursor:
            cursor.execute(union_query, params)
            
            # Fetch in chunks to handle large datasets
            while True:
                batch = cursor.fetchmany(20000)
                if not batch:
                    break
                for row in batch:
                    writer.writerow([
                        row[0].strftime('%Y-%m-%d %H:%M:%S') if row[0] else '',
                        row[1].strftime('%Y-%m-%d %H:%M:%S') if row[1] else '',
                        row[2], row[3], row[11], row[12], row[6],
                        row[4], row[5], row[9], row[10], row[7], row[8]
                    ])

        return response

    except Exception as e:
        return HttpResponse(f"Error generating export: {str(e)}", status=500)
    
def export_intout(request):
    start_date = request.GET.get('start_date')
    start_time = request.GET.get('start_time', '00:00:00')
    end_date = request.GET.get('end_date')
    end_time = request.GET.get('end_time', '23:59:59')
    call_statistic = request.GET.get('call_stat')
    incoming_provider = request.GET.get('provider')
    outgoing_provider = request.GET.get('outgoing_provider')
    destination = request.GET.get('countryname')
    incoming_route = request.GET.get('incoming_ans_route')
    outgoing_route = request.GET.get('outgoingANSrouteInput')
    filename = request.GET.get('filename', 'domestic_export')
    export_format = request.GET.get('format', 'csv').lower()

    try:
        # Convert to datetime objects
        start_datetime = f"{start_date} {start_time}.000000"
        end_datetime = f"{end_date} {end_time}.999999"
        
        start_datetime_obj = timezone.make_aware(datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S.%f'))
        end_datetime_obj = timezone.make_aware(datetime.strptime(end_datetime, '%Y-%m-%d %H:%M:%S.%f'))

        # Convert to UTC
        start_datetime_obj = start_datetime_obj.astimezone(pytz.utc)
        end_datetime_obj = end_datetime_obj.astimezone(pytz.utc)

        # Determine which tables to query based on date range
        start_day = start_datetime_obj.day
        end_day = end_datetime_obj.day

        if start_day > end_day:
            table_names = [f"btl_performance.cdr_intout{str(i).zfill(2)}" for i in range(start_day, 32)]
            table_names += [f"btl_performance.cdr_intout{str(i).zfill(2)}" for i in range(1, end_day + 1)]
        else:
            table_names = [f"btl_performance.cdr_intout{str(i).zfill(2)}" for i in range(start_day, end_day + 1)]

        base_query = """
        SELECT ca.StartTime, ca.EndTime, ca.OriginatingCallingNumber, 
            ca.OriginatingCalledNumber, ca.OriginatingIP, 
            ca.TerminatingIP, ca.DurationSec, ca.EgressQ850CauseCodeValue,
            ca.IngressReleaseCodeValue, 
            ca.IncomingRoute, ca.OutgoingRoute,
            cn.Name,
            partner_in.PartnerName AS InPartnerName, 
            partner_out.PartnerName AS OutPartnerName
        FROM {table} AS ca 
        LEFT JOIN btl_performance.partner AS partner_in ON ca.InPartnerId = partner_in.idPartner 
        RIGHT JOIN btl_performance.partner AS partner_out ON ca.OutPartnerId = partner_out.idPartner
        JOIN btl_performance.country AS cn ON ca.B_CountryCode = cn.Code
        WHERE ca.StartTime >= %s AND ca.StartTime <= %s
        """

        where_clauses = []
        params = [start_datetime, end_datetime]

        if call_statistic == '1':  
            where_clauses.append("ca.DurationSec > 0")
        elif call_statistic == '2':  
            where_clauses.append("ca.DurationSec = 0")

        if incoming_provider:
            where_clauses.append("partner_in.idPartner = %s")
            params.append(incoming_provider)

        if outgoing_provider:
            where_clauses.append("partner_out.idPartner = %s")
            params.append(outgoing_provider)

        if destination:
            where_clauses.append("B_CountryCode = %s")
            params.append(destination)

        if incoming_route:
            where_clauses.append("ca.IncomingRoute = %s")
            params.append(incoming_route)
        if outgoing_route:
            where_clauses.append("ca.OutgoingRoute = %s")
            params.append(outgoing_route)

        queries = []
        for table in table_names:
            query = base_query.format(table=table)
            if where_clauses:
                query += " AND " + " AND ".join(where_clauses)
            queries.append(query)

        union_query = " UNION ALL ".join(queries)
        params = params * len(table_names)

        with connection.cursor() as cursor:
            count_query = f"SELECT COUNT(*) FROM ({union_query}) AS total_count"
            cursor.execute(count_query, params)

        if export_format == 'xlsx':
            try:
                from openpyxl import Workbook
                response = HttpResponse(
                    content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    headers={'Content-Disposition': f'attachment; filename="{filename}.xlsx"'},
                )
                
                wb = Workbook()
                ws = wb.active
                ws.title = "IntOut"
                
                # Write headers
                headers = [
                    'Start Time', 'End Time', 'A Party', 'B Party', 'In Partner',
                    'Out Partner', 'Duration (Sec)', 'Originating IP', 'Terminating IP', 'Country',
                    'Incoming Route', 'Outgoing Route', 'Cause Code Eg', 'Cause Code In'
                ]
                ws.append(headers)
                
                # Stream data
                
                with connection.cursor() as cursor:
                    cursor.execute(union_query, params)
                    
                    while True:
                        batch = cursor.fetchmany(20000)
                        if not batch:
                            break
                        for row in batch:
                            ws.append([
                                row[0].strftime('%Y-%m-%d %H:%M:%S') if row[0] else '',
                                row[1].strftime('%Y-%m-%d %H:%M:%S') if row[1] else '',
                                row[2], row[3], row[12], row[13], row[6],
                                row[4], row[5], row[11], row[9], row[10], row[7], row[8]
                            ])
                
                wb.save(response)
                return response
                
            except ImportError:
                # Fallback to CSV if openpyxl not available
                export_format = 'csv'

        # Default to CSV export
        response = HttpResponse(
            content_type='text/csv',
            headers={'Content-Disposition': f'attachment; filename="{filename}.csv"'},
        )

        writer = csv.writer(response)
        
        # Write header
        writer.writerow([
            'Start Time', 'End Time', 'A Party', 'B Party', 'In Partner',
            'Out Partner', 'Duration (Sec)', 'Originating IP', 'Terminating IP', 'Country',
            'Incoming Route', 'Outgoing Route', 'Cause Code Eg', 'Cause Code In'
        ])

        # Execute query and stream results
        with connection.cursor() as cursor:
            cursor.execute(union_query, params)
            
            # Fetch in chunks to handle large datasets
            while True:
                batch = cursor.fetchmany(20000)
                if not batch:
                    break
                for row in batch:
                    writer.writerow([
                        row[0].strftime('%Y-%m-%d %H:%M:%S') if row[0] else '',
                        row[1].strftime('%Y-%m-%d %H:%M:%S') if row[1] else '',
                        row[2], row[3], row[12], row[13], row[6],
                        row[4], row[5], row[11], row[9], row[10], row[7], row[8]
                    ])

        return response

    except Exception as e:
        return HttpResponse(f"Error generating export: {str(e)}", status=500)