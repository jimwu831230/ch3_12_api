from django.shortcuts import render
from django.http import HttpResponse
from myapp.models import *
from django.forms.models import model_to_dict
from django.shortcuts import redirect
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import JsonResponse

# Create your views here.
def search_list(request):
    if 'cname' in request.GET:
        cname = request.GET['cname']
        print(cname)
        # resultList = students.objects.filter(cname=cname) # 等於是不好的寫法
        resultList = students.objects.filter(cname__contains=cname) #Like查詢
    else:
        resultList = students.objects.all().order_by('-cid')

    for item in resultList:
        print(model_to_dict(item))
    # return HttpResponse("Hello, this is the search list page.")
    errormessage=""
    # resultList=[] # 模擬查詢結果為空
    if not resultList:
        errormessage="No data found."
    # return render(request,'search_list.html',locals())
    return render(request,'search_list.html',{'resultList':resultList,'errormessge':errormessage})

def search_name(request):

    return render(request,'search_name.html')

# from django.db.models import Q
def index(request):
    if 'site_search' in request.GET:
        site_search = request.GET['site_search']
        site_search = site_search.strip() # 去除前後空白
        keywords = site_search.split() # 以空白分割成多個關鍵字
        print(keywords)
        # print(f"site_search: {site_search}")
        # 一個關鍵字+搜尋一個欄位
        # resultList = students.objects.filter(cname__contains=site_search).order_by('cid') #Like查詢
        # resultList = students.objects.filter(
        #     Q(cname__contains=site_search) |
        #     Q(cname__contains=site_search) |
        #     Q(cbirthday__contains=site_search) |
        #     Q(cemail__contains=site_search) |
        #     Q(cphone__contains=site_search) |
        #     Q(caddr__contains=site_search)
        # )
        # 多個關鍵字+搜尋多個欄位
        # 方法一：Q物件+迴圈
        # query = Q() # 建立一個空的Q物件
        # for keyword in keywords:
        #     query |= Q(cname__contains=keyword) | Q(csex__contains=keyword) | Q(cbirthday__contains=keyword) | Q(cemail__contains=keyword) | Q(cphone__contains=keyword) | Q(caddr__contains=keyword) # 將每個關鍵字加入Q物件，使用OR運算符
        # resultList = students.objects.filter(query).order_by('cid')
        # 方法二：Q物件+迴圈+管道運算符
        # q_objects = Q() # 建立一個空的Q物件
        # for keyword in keywords:
        #     q_objects |= (
        #         Q(cname__contains=keyword) |
        #         Q(csex__contains=keyword) |
        #         Q(cbirthday__contains=keyword) |
        #         Q(cemail__contains=keyword) |
        #         Q(cphone__contains=keyword) |
        #         Q(caddr__contains=keyword)
        #     )
        # resultList = students.objects.filter(q_objects).order_by('cid')
        # 方法三：Q物件+迴圈+add()方法
        q_objects = Q() # 建立一個空的Q物件
        for keyword in keywords:
            q_objects.add(Q(cname__contains=keyword),Q.OR)
            q_objects.add(Q(csex__contains=keyword),Q.OR) 
            q_objects.add(Q(cbirthday__contains=keyword),Q.OR)
            q_objects.add(Q(cemail__contains=keyword),Q.OR)
            q_objects.add(Q(cphone__contains=keyword),Q.OR)
            q_objects.add(Q(caddr__contains=keyword),Q.OR)
        print(q_objects)
        resultList = students.objects.filter(q_objects).order_by('cid')
        
    else:
        resultList = students.objects.all().order_by('cid')

    for item in resultList:
        print(model_to_dict(item))
    data_count = len(resultList) #先在此算好有幾筆資料再拋到樣板去
    print(f"Total data count:{data_count}")
    status = True
    errormessage = ""
    if not resultList:
        status = False
        errormessage = "No data Found."
    # return HttpResponse("hello, this is index page.")


    # from django.core.paginator import Paginator
    # 分頁設定，每頁顯示2筆資料
    paginator = Paginator(resultList, 2)
    page_number = request.GET.get('page') # 取得目前頁碼
    page_obj = paginator.get_page(page_number) # 取得目前頁面的資料
    print(f"Current page number: {page_number}")
    for item in page_obj:
        print(model_to_dict(item))

    return render(request,'index.html',
                  {'resultList':resultList,
                   'status':status,
                   'errormessage':errormessage,
                   'data_count':data_count,
                   'page_obj':page_obj
                   }
                  ) #也可以用locals()全部拋過去
# from django.shortcuts import redirect
def post(request):
    if request.method == 'POST':
        cname=request.POST.get('cname')
        csex = request.POST.get('csex')
        cbirthday = request.POST.get('cbirthday')
        cemail = request.POST.get('cemail')
        cphone = request.POST.get('cphone')
        caddr = request.POST.get('caddr')
        print(f"Received POST data: cname:{cname}, csex:{csex}, cbirthday:{cbirthday}, cemail:{cemail}, cphone:{cphone}, caddr:{caddr}")
        add = students(cname=cname, csex=csex, cbirthday=cbirthday, cemail=cemail, cphone=cphone, caddr=caddr)
        add.save()

        return redirect('index') # 送出後導回首頁
        # return HttpResponse("已送出 POST 請求")
    else:
        return render(request,'post.html')
    # return HttpResponse("hello, this is the post page.")
def edit(request,id):
    print(id)
    if request.method == 'POST':
        cname = request.POST.get('cname')
        csex = request.POST.get('csex')
        cbirthday = request.POST.get('cbirthday')
        cemail = request.POST.get('cemail')
        cphone = request.POST.get('cphone')
        caddr = request.POST.get('caddr')
        print(f"Received POST data: cname:{cname}, csex:{csex}, cbirthday:{cbirthday}, cemail:{cemail}, cphone:{cphone}, caddr:{caddr}")
        update = students.objects.get(cid=id)
        update.cname = cname
        update.csex = csex
        update.cbirthday = cbirthday
        update.cemail = cemail
        update.cphone = cphone
        update.caddr = caddr
        update.save()
        return redirect('index') # 送出後導回首頁
        # return HttpResponse("已送出 POST 請求")
    else:
        obj_data = students.objects.get(cid=id)
        print(model_to_dict(obj_data))
        # return HttpResponse(f"hello, this is the edit page. id={id}")
        return render(request,'edit.html',{'obj_data':obj_data})
    
def delete(request,id):
    print(id)
    if request.method == 'POST':
        delete_data = students.objects.get(cid=id)
        delete_data.delete()
        return redirect('index') # 送出後導回首頁
        # return HttpResponse("已送出 POST 請求")
    else:
        obj_data = students.objects.get(cid=id)
        print(model_to_dict(obj_data))
        return render(request,'delete.html',{'obj_data':obj_data})
# from django.http import JsonResponse
def getAllItems(request):
    # resultList = students.objects.all().order_by('cid')
    # print(type(resultList))
    # for item in resultList:
        # print(model_to_dict(item))
    #    print(type(item))
    resultObject = students.objects.all().order_by('cid') 
    resultList = list(resultObject.values()) # 將querySet內object轉成【list，元素為dict】的型態
    # print(type(resultList))
    # for item in resultList:
    #     print(type(item))

    # return HttpResponse("hello")
    return JsonResponse(resultList, safe=False)
    # safe = True ，只允許傳入dict
    # safe = False，只允許傳非dict

def getItem(request, id):
    try:
        obj = students.objects.get(cid=id) #取得單一object
        # print(model_to_dict(obj))
        resultDict = model_to_dict(obj) #將oject轉成dict
        return JsonResponse(resultDict, safe=False)
        # return HttpResponse("Hello")
    except:
        # return HttpResponse("false")
        return JsonResponse({"error":"Item not found"},status=404)