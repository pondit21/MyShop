import { useEffect, useState, type FormEvent } from 'react'
import { ArrowRight, Check, LoaderCircle, Plus, Store, Trash2, X } from 'lucide-react'
import { authApi, categoryApi, productApi, vendorApi, type Category, type Product, type Vendor, type VendorApplication } from './api'
import './SellerPortal.css'

type Props = { open: boolean; onClose: () => void; onRequestSignIn: () => void }

export default function SellerPortal({ open, onClose, onRequestSignIn }: Props) {
  const [vendor, setVendor] = useState<Vendor | null>(null)
  const [isAdmin, setIsAdmin] = useState(false)
  const [applications, setApplications] = useState<VendorApplication[]>([])
  const [products, setProducts] = useState<Product[]>([])
  const [categories, setCategories] = useState<Category[]>([])
  const [editing, setEditing] = useState<Product | null>(null)
  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [signedIn, setSignedIn] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  async function loadProducts() {
    const [productResult, categoryResult] = await Promise.all([
      productApi.getMine(),
      categoryApi.getAll({ limit: 100, is_active: true }),
    ])
    setProducts(productResult.data.products)
    setCategories(categoryResult.data.categories)
  }

  useEffect(() => {
    if (!open) return
    setError('')
    setNotice('')
    setVendor(null)
    setIsAdmin(false)
    setApplications([])
    setProducts([])
    setEditing(null)
    if (!localStorage.getItem('token')) {
      setSignedIn(false)
      return
    }
    setSignedIn(true)
    setLoading(true)
    void (async () => {
      try {
        const profile = await authApi.me()
        if (['admin', 'superadmin'].includes(profile.data.role)) {
          setIsAdmin(true)
          const result = await vendorApi.listApplications()
          setApplications(result.data.vendors)
          return
        }
        const result = await vendorApi.getMine()
        setVendor(result.data)
        if (result.data.status === 'approved') await loadProducts()
      } catch (requestError: any) {
        if (requestError?.response?.status === 404) setVendor(null)
        else if (requestError?.response?.status === 401) setSignedIn(false)
        else setError(requestError?.response?.data?.detail || 'Could not load your seller account.')
      } finally { setLoading(false) }
    })()
  }, [open])

  async function apply(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = new FormData(event.currentTarget)
    setSaving(true); setError(''); setNotice('')
    try {
      const result = await vendorApi.apply({
        store_name: String(form.get('store_name')).trim(),
        description: String(form.get('description') || '').trim() || undefined,
        business_email: String(form.get('business_email') || '').trim() || undefined,
        business_phone: String(form.get('business_phone') || '').trim() || undefined,
        business_address: String(form.get('business_address') || '').trim() || undefined,
      })
      setVendor(result.data)
      setNotice('Application submitted. Your store will open after admin approval.')
    } catch (requestError: any) {
      setError(requestError?.response?.data?.detail || 'Could not submit the vendor application.')
    } finally { setSaving(false) }
  }

  async function saveProduct(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!vendor) return
    const form = event.currentTarget
    const values = new FormData(form)
    const price = Number(values.get('price'))
    const discount = Math.min(90, Math.max(0, Number(values.get('discount') || 0)))
    const description = String(values.get('description') || '').trim()
    const data = {
      name: String(values.get('name')).trim(),
      sku: String(values.get('sku') || '').trim() || null,
      description: description || null,
      short_description: description.slice(0, 500) || null,
      price,
      sale_price: discount ? Number((price * (1 - discount / 100)).toFixed(2)) : null,
      stock_quantity: Number(values.get('stock_quantity')),
      category_id: String(values.get('category_id') || '') || null,
      vendor_id: vendor.id,
      status: String(values.get('status') || 'active'),
      is_active: String(values.get('status') || 'active') === 'active',
      tags: String(values.get('tags') || '').trim() || null,
    }
    setSaving(true); setError(''); setNotice('')
    try {
      if (editing) {
        const { vendor_id: _vendorId, is_active: _isActive, ...updateData } = data
        await productApi.update(editing.id, updateData)
        setNotice('Product updated.')
      } else {
        await productApi.create(data)
        setNotice('Product added to your store.')
      }
      await loadProducts()
      setEditing(null)
      form.reset()
    } catch (requestError: any) {
      setError(requestError?.response?.data?.detail || 'Could not save the product.')
    } finally { setSaving(false) }
  }

  async function removeProduct(product: Product) {
    if (!window.confirm(`Delete ${product.name} from your store?`)) return
    setError(''); setNotice('')
    try {
      await productApi.delete(product.id)
      setProducts(current => current.filter(item => item.id !== product.id))
      if (editing?.id === product.id) setEditing(null)
      setNotice('Product deleted.')
    } catch (requestError: any) {
      setError(requestError?.response?.data?.detail || 'Could not delete the product.')
    }
  }

  async function reviewApplication(application: VendorApplication, status: 'approved' | 'rejected') {
    setSaving(true); setError(''); setNotice('')
    try {
      await vendorApi.review(application.id, status)
      setApplications(current => current.filter(item => item.id !== application.id))
      setNotice(`${application.store_name} ${status}.`)
    } catch (requestError: any) {
      setError(requestError?.response?.data?.detail || 'Could not update the application.')
    } finally { setSaving(false) }
  }

  if (!open) return null

  return <div className="seller-backdrop" onMouseDown={event => { if (event.target === event.currentTarget) onClose() }}>
    <section className="seller-panel" role="dialog" aria-modal="true" aria-labelledby="seller-title">
      <header className="seller-header"><div className="seller-brand-icon"><Store size={19}/></div><div><span className="section-kicker">MYSHOP MARKETPLACE</span><h2 id="seller-title">Seller centre</h2></div><button className="seller-close" onClick={onClose} aria-label="Close seller centre"><X size={19}/></button></header>
      <div className="seller-content">
        {loading ? <div className="seller-loading"><LoaderCircle className="seller-spinner" size={22}/> Loading seller account…</div>
          : !signedIn ? <div className="seller-intro"><div className="seller-icon-large"><Store size={28}/></div><span className="section-kicker">START SELLING</span><h3>Open your shop on MyShop</h3><p>Create a seller account, submit your store details and start listing products after approval.</p><button className="primary-button" onClick={onRequestSignIn}>Sign in or create account <ArrowRight size={16}/></button></div>
          : isAdmin ? <section className="seller-admin"><span className="section-kicker">MARKETPLACE ADMIN</span><h3>Seller applications <span>{applications.length}</span></h3>{notice && <div className="seller-notice success">{notice}</div>}{error && <div className="seller-notice error">{error}</div>}{applications.length ? applications.map(application => <article className="seller-application-card" key={application.id}><div><span className="seller-status pending">PENDING</span><h4>{application.store_name}</h4><p>{application.description || 'No store description provided.'}</p><small>{application.business_email || 'No business email'}</small></div><div className="seller-application-actions"><button disabled={saving} className="seller-approve" onClick={() => reviewApplication(application, 'approved')}><Check size={14}/> Approve</button><button disabled={saving} className="seller-reject" onClick={() => reviewApplication(application, 'rejected')}>Reject</button></div></article>) : <div className="seller-empty">No pending seller applications.</div>}</section>
          : vendor?.status === 'pending' ? <div className="seller-status-card"><span className="seller-status pending">APPLICATION IN REVIEW</span><h3>{vendor.store_name}</h3><p>Your application is with the MyShop admin team. Once approved, you can add products from this panel.</p><button className="seller-secondary" onClick={() => { setLoading(true); vendorApi.getMine().then(async r => { setVendor(r.data); if (r.data.status === 'approved') await loadProducts() }).catch(() => {}).finally(() => setLoading(false)) }}>Refresh status</button></div>
          : vendor && vendor.status !== 'approved' ? <div className="seller-status-card"><span className="seller-status rejected">{vendor.status.toUpperCase()}</span><h3>{vendor.store_name}</h3><p>Contact the MyShop admin team for help with this application.</p></div>
          : vendor?.status === 'approved' ? <>
            <div className="seller-welcome"><div><span className="section-kicker">YOUR STORE</span><h3>{vendor.store_name}</h3></div><span className="seller-status approved"><Check size={13}/> APPROVED</span></div>
            {notice && <div className="seller-notice success">{notice}</div>}{error && <div className="seller-notice error">{error}</div>}
            <section className="seller-form-section"><div className="seller-section-title"><div><span className="section-kicker">CATALOGUE</span><h3>{editing ? 'Edit product' : 'Add a product'}</h3></div>{editing && <button className="seller-secondary" onClick={() => setEditing(null)}>Cancel edit</button>}</div>
              <form className="seller-product-form" key={editing?.id || 'new-product'} onSubmit={saveProduct}>
                <label>Product name<input name="name" required minLength={2} maxLength={255} defaultValue={editing?.name || ''} placeholder="Classic cotton T-shirt"/></label>
                <label>Product code / SKU<input name="sku" maxLength={100} defaultValue={editing?.sku || ''} placeholder="TSH-001"/></label>
                <label>Category<select name="category_id" defaultValue={editing?.category_id || ''}><option value="">Choose category</option>{categories.map(category => <option value={category.id} key={category.id}>{category.name}</option>)}</select></label>
                <label>Price (BDT)<input name="price" type="number" required min="0.01" step="0.01" defaultValue={editing?.price || ''} placeholder="1200"/></label>
                <label>Discount (%)<input name="discount" type="number" min="0" max="90" step="1" defaultValue={editing?.sale_price && editing.price ? Math.round((1 - editing.sale_price / editing.price) * 100) : ''} placeholder="10"/></label>
                <label>Stock quantity<input name="stock_quantity" type="number" required min="0" step="1" defaultValue={editing?.stock_quantity ?? 1}/></label>
                {editing && <label>Listing status<select name="status" defaultValue={editing.status}><option value="active">Active</option><option value="draft">Draft</option><option value="inactive">Inactive</option></select></label>}
                <label className="seller-wide">Description<textarea name="description" rows={3} maxLength={5000} defaultValue={editing?.description || ''} placeholder="Fabric, fit, sizes, care instructions…"/></label>
                <label className="seller-wide">Tags / sizes / colors<input name="tags" maxLength={500} defaultValue={editing?.tags || ''} placeholder="cotton, black, white, S-XL"/></label>
                <button className="primary-button seller-submit" disabled={saving}>{saving ? 'Saving…' : editing ? 'Save changes' : <><Plus size={16}/> Add product</>}</button>
              </form>
            </section>
            <section className="seller-products"><div className="seller-section-title"><div><span className="section-kicker">YOUR INVENTORY</span><h3>Products <span>{products.length}</span></h3></div></div>
              {products.length ? <div className="seller-table-wrap"><table><thead><tr><th>Product ID</th><th>Code</th><th>Product</th><th>Price / discount</th><th>Stock</th><th>Status</th><th/></tr></thead><tbody>{products.map(product => <tr key={product.id}><td className="seller-id" title={product.id}>{product.id}</td><td>{product.sku || '—'}</td><td><b>{product.name}</b><small>{product.description || 'No description'}</small></td><td>{product.sale_price ? <><del>৳{product.price}</del> ৳{product.sale_price}<small>{Math.round((1 - product.sale_price / product.price) * 100)}% off</small></> : `৳${product.price}`}</td><td>{product.stock_quantity}</td><td><span className={`seller-row-status ${product.status}`}>{product.status}</span></td><td className="seller-actions"><button onClick={() => { setEditing(product); setError(''); setNotice('') }}>Edit</button><button aria-label={`Delete ${product.name}`} onClick={() => removeProduct(product)}><Trash2 size={14}/></button></td></tr>)}</tbody></table></div> : <div className="seller-empty">Your products will appear here. Add your first listing above.</div>}
            </section>
          </>
          : <div className="seller-apply"><span className="section-kicker">BECOME A SELLER</span><h3>Bring your products to MyShop</h3><p>Apply with your store details. Our team reviews every seller before their products go live.</p>{error && <div className="seller-notice error">{error}</div>}<form onSubmit={apply}>
            <label>Store name<input name="store_name" required minLength={3} maxLength={150} placeholder="Your brand or shop name"/></label>
            <label>About your store<textarea name="description" rows={3} maxLength={1000} placeholder="What do you sell? Tell customers about your shop."/></label>
            <div className="seller-fields-two"><label>Business email<input name="business_email" type="email" placeholder="hello@yourshop.com"/></label><label>Phone number<input name="business_phone" type="tel" maxLength={20} placeholder="01XXXXXXXXX"/></label></div>
            <label>Business address<input name="business_address" maxLength={500} placeholder="Area, city"/></label>
            <button className="primary-button seller-submit" disabled={saving}>{saving ? 'Submitting…' : <>Submit application <ArrowRight size={16}/></>}</button>
          </form></div>}
      </div>
    </section>
  </div>
}
