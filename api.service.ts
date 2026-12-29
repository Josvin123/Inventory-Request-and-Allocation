import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
export interface Item { id:number; name:string; category:string; available_quantity:number; is_active:boolean; }
export interface RequestRecord { id:number; employee_name:string; employee_username:string; item:number; item_name:string; item_category:string; quantity:number; purpose:string; status:string; created_at:string; }
@Injectable({providedIn:'root'})
export class ApiService {
  private base='http://localhost:8000/api';
  constructor(private http:HttpClient){}
  login(username:string,password:string){return this.http.post<any>(`${this.base}/auth/login/`,{username,password});}
  me(){return this.http.get<any>(`${this.base}/me/`);}
  items(){return this.http.get<any>(`${this.base}/items/?page_size=100`);}
  createItem(data:Partial<Item>){return this.http.post<Item>(`${this.base}/items/`,data);}
  updateItem(id:number,data:Partial<Item>){return this.http.patch<Item>(`${this.base}/items/${id}/`,data);}
  requests(params:any={}){let p=new HttpParams();Object.keys(params).forEach(k=>{if(params[k])p=p.set(k,params[k]);});return this.http.get<any>(`${this.base}/requests/`,{params:p});}
  createRequest(data:any){return this.http.post<RequestRecord>(`${this.base}/requests/`,data);}
  action(id:number,action:'approve'|'reject'|'cancel'){return this.http.post(`${this.base}/requests/${id}/${action}/`,{});}
  stats(){return this.http.get<any>(`${this.base}/dashboard/stats/`);}
}
