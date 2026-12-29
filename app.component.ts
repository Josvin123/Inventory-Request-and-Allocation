import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule, ReactiveFormsModule, FormBuilder, Validators } from '@angular/forms';
import { ApiService, Item, RequestRecord } from './api.service';

@Component({selector:'app-root',standalone:true,imports:[CommonModule,FormsModule,ReactiveFormsModule],templateUrl:'./app.component.html'})
export class AppComponent implements OnInit {
  user:any=null; items:Item[]=[]; requests:RequestRecord[]=[]; stats:any={}; message=''; error=''; loading=false;
  search=''; statusFilter=''; employeeFilter=''; editingId:number|null=null;
  loginForm; requestForm; itemForm; 
  constructor(private api:ApiService, private fb:FormBuilder){
    this.loginForm=fb.group({username:['',[Validators.required]],password:['',[Validators.required]]});
    this.requestForm=fb.group({item:[null,Validators.required],quantity:[1,[Validators.required,Validators.min(1)]],purpose:['',[Validators.required,Validators.maxLength(500)]]});
    this.itemForm=fb.group({name:['',[Validators.required]],category:['',[Validators.required]],available_quantity:[0,[Validators.required,Validators.min(0)]],is_active:[true]});
  }
  ngOnInit(){if(localStorage.getItem('access_token'))this.loadUser();}
  get isAdmin(){return this.user?.role==='admin'||this.user?.is_staff;}
  login(){this.clear();if(this.loginForm.invalid)return;this.loading=true;this.api.login(this.loginForm.value.username!,this.loginForm.value.password!).subscribe({next:t=>{localStorage.setItem('access_token',t.access);localStorage.setItem('refresh_token',t.refresh);this.loadUser();},error:e=>this.fail(e),complete:()=>this.loading=false});}
  loadUser(){this.api.me().subscribe({next:u=>{this.user=u;this.refresh();},error:()=>this.logout()});}
  logout(){localStorage.clear();this.user=null;this.items=[];this.requests=[];}
  refresh(){this.loadItems();this.loadRequests();if(this.isAdmin)this.loadStats();}
  loadItems(){this.api.items().subscribe({next:r=>this.items=r.results??r,error:e=>this.fail(e)});}
  loadRequests(){const p=this.isAdmin?{search:this.search,status:this.statusFilter,employee:this.employeeFilter}:{ };this.api.requests(p).subscribe({next:r=>this.requests=r.results??r,error:e=>this.fail(e)});}
  loadStats(){this.api.stats().subscribe({next:s=>this.stats=s,error:e=>this.fail(e)});}
  submitRequest(){this.clear();if(this.requestForm.invalid)return;this.api.createRequest(this.requestForm.value).subscribe({next:()=>{this.message='Request submitted successfully.';this.requestForm.reset({quantity:1});this.refresh();},error:e=>this.fail(e)});}
  saveItem(){this.clear();if(this.itemForm.invalid)return;const data=this.itemForm.value;const call=this.editingId?this.api.updateItem(this.editingId,data):this.api.createItem(data);call.subscribe({next:()=>{this.message='Inventory item saved.';this.itemForm.reset({name:'',category:'',available_quantity:0,is_active:true});this.editingId=null;this.refresh();},error:e=>this.fail(e)});}
  editItem(item:Item){this.editingId=item.id;this.itemForm.patchValue(item);}
  toggleItem(item:Item){this.api.updateItem(item.id,{is_active:!item.is_active}).subscribe({next:()=>this.refresh(),error:e=>this.fail(e)});}
  runAction(r:RequestRecord,a:'approve'|'reject'|'cancel'){this.clear();this.api.action(r.id,a).subscribe({next:()=>{this.message=`Request ${a}d successfully.`;this.refresh();},error:e=>this.fail(e)});}
  filter(){this.loadRequests();}
  clear(){this.message='';this.error='';}
  fail(e:any){this.loading=false;this.error=e?.error?.detail||e?.error?.quantity?.[0]||e?.error?.item?.[0]||'Something went wrong. Please check the details and try again.';}
}
