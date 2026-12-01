import { useEffect, useMemo, useState } from 'react'
import { ArrowRight, Check, ChevronDown, Heart, Menu, Search, ShoppingBag, SlidersHorizontal, X, Star, PackageCheck, Plus, Minus } from 'lucide-react'
import { authApi, categoryApi, productApi, vendorApi, type Category, type Product, type Vendor } from './api'
import './App.css'
import ChatWidget from './ChatWidget'
import SellerPortal from './SellerPortal'

const money = (value: number) => new Intl.NumberFormat('en-BD', { style: 'currency', currency: 'BDT', maximumFractionDigits: 0 }).format(value)
type DemoAccount = { full_name: string; email: string; salt: string; password_hash: string }
const bytesToHex = (bytes: Uint8Array) => Array.from(bytes, byte => byte.toString(16).padStart(2, '0')).join('')
async function hashDemoPassword(password: string, salt: string) {
  const key = await crypto.subtle.importKey('raw', new TextEncoder().encode(password), 'PBKDF2', false, ['deriveBits'])
  const bits = await crypto.subtle.deriveBits({ name: 'PBKDF2', salt: new TextEncoder().encode(salt), iterations: 120000, hash: 'SHA-256' }, key, 256)
  return bytesToHex(new Uint8Array(bits))
}
function readDemoAccounts(): DemoAccount[] {
  try { return JSON.parse(localStorage.getItem('myshop-demo-accounts') || '[]') as DemoAccount[] } catch { return [] }
}
function authErrorMessage(error: any) {
  const detail = error.response?.data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) return detail.map((item: any) => item.msg).filter(Boolean).join(', ')
  if (error.response?.status === 404) return 'The authentication endpoint was not found. Restart the backend and try again.'
  return error.response?.status >= 500 ? 'The server or database is unavailable. Start the backend/database, or use a local demo account.' : 'Could not sign in. Please check your details and try again.'
}

const bnDigits = (value: string) => value.replace(/[০-৯]/g, digit => String('০১২৩৪৫৬৭৮৯'.indexOf(digit)))
function smartProductMatches(products: Product[], input: string, onlyDiscount = false) {
  const text = bnDigits(input.toLowerCase()).replace(/,/g, '')
  const maxMatch = text.match(/(?:under|below|less than|up to|max(?:imum)?|within|niche|kom|er niche|theke kom)\s*৳?\s*(\d+)/) || text.match(/(\d+)\s*(?:tk|taka|৳)/)
  const minMatch = text.match(/(?:above|over|more than|at least|beshi)\s*৳?\s*(\d+)/)
  const maxPrice = maxMatch ? Number(maxMatch[1]) : null
  const minPrice = minMatch ? Number(minMatch[1]) : null
  const colorAliases: Record<string, string[]> = { navy: ['navy'], blue: ['blue','sky','nil'], white: ['white','sada','shada'], black: ['black','kalo'], pink: ['pink'], grey: ['grey','gray'], red: ['red','lal'], green: ['green','shobuj'], beige: ['beige'], khaki: ['khaki'], brown: ['brown'], yellow: ['yellow','holud'] }
  const color = Object.entries(colorAliases).find(([, aliases]) => aliases.some(alias => new RegExp(`\\b${alias}\\b`).test(text)))
  const discount = onlyDiscount || /\b(discount|sale|offer|offers|deal|deals|off|chhar)\b/.test(text) || text.includes('ছাড়')
  const kind = /\b(shirt|shirts|blouse|polo|uniform|formal)\b/.test(text) ? 'shirt' : /\b(short|shorts)\b/.test(text) ? 'shorts' : /\b(pen|pencil|notebook|book|stationery|supplies|ruler|bag|eraser)\b/.test(text) ? 'supply' : ''
  const ignored = new Set(['under','below','less','than','up','to','maximum','max','within','above','over','more','at','least','niche','kom','er','theke','beshi','tk','taka','৳','shirt','shirts','blouse','polo','uniform','formal','short','shorts','school','pen','pencil','notebook','book','stationery','supplies','ruler','bag','eraser','discount','sale','offer','offers','deal','deals','off','chhar','find','show','me','want','need','for','a','the','in','and','price','color','colour','sada','shada','kalo','lal','shobuj','nil','holud'])
  const terms = text.replace(/(?:under|below|less than|up to|max(?:imum)?|within|above|over|more than|at least|niche|kom|beshi)?\s*৳?\s*\d+\s*(?:tk|taka|৳)?/g, ' ').split(/\s+/).filter(word => word.length > 1 && !ignored.has(word) && !Object.values(colorAliases).flat().includes(word))
  return products.filter(product => {
    const productText = `${product.name} ${product.description || ''} ${product.tags || ''}`.toLowerCase()
    const price = product.sale_price ?? product.price
    if (maxPrice !== null && price > maxPrice) return false
    if (minPrice !== null && price < minPrice) return false
    if (color && !color[1].some(alias => productText.includes(alias))) return false
    if (discount && !product.sale_price) return false
    if (kind === 'shirt' && !/shirt|blouse|polo|uniform|formal/.test(productText)) return false
    if (kind === 'shorts' && !/short/.test(productText)) return false
    if (kind === 'supply' && !/pen|pencil|notebook|book|stationery|suppl|ruler|bag|eraser|paint|scissor|glue|crayon|paper|stapler|highlighter/.test(productText)) return false
    return terms.every(term => productText.includes(term))
  })
}

const demoCategories: Category[] = [
  { id: 'demo-formal', name: 'Formal Shirts', slug: 'formal-shirts', description: null, image_url: null, is_active: true },
  { id: 'demo-school-shirt', name: 'School Shirts', slug: 'school-shirts', description: null, image_url: null, is_active: true },
  { id: 'demo-shorts', name: 'School Shorts', slug: 'school-shorts', description: null, image_url: null, is_active: true },
  { id: 'demo-stationery', name: 'School Supplies', slug: 'school-supplies', description: null, image_url: null, is_active: true },
]
const demoProducts: Product[] = (() => {
  const groups = [
    { category: 'demo-formal', names: ['Oxford White Formal Shirt','Sky Blue Slim Fit Shirt','Navy Stripe Cotton Shirt','Classic Pink Formal Shirt','Black Poplin Office Shirt','Blue Check Casual Shirt','Light Grey Oxford Shirt','Premium White Dobby Shirt','Mint Green Cotton Shirt','Navy Office Shirt','Burgundy Stripe Shirt','Soft Linen Beige Shirt','Regular Fit Blue Shirt','Micro Check Formal Shirt','Charcoal Button Down Shirt'] },
    { category: 'demo-school-shirt', names: ['Boys White School Shirt','Girls White School Blouse','Junior Short Sleeve Uniform Shirt','Boys Long Sleeve Uniform Shirt','Classic White School Shirt','Blue Collar School Shirt','School House Sports Polo','Girls Peter Pan Collar Blouse','Easy Care Uniform Shirt','Primary School White Shirt','Senior School Shirt','Cotton Uniform Shirt','School Prefect Shirt'] },
    { category: 'demo-shorts', names: ['Navy School Shorts','Grey Uniform Shorts','Boys Cotton School Shorts','Elastic Waist School Shorts','Classic Khaki School Shorts','Junior Navy Shorts','School PE Sports Shorts','Pleated Grey School Shorts','Everyday Cotton Shorts','Boys Black Uniform Shorts','Lightweight Summer Shorts'] },
    { category: 'demo-stationery', names: ['Smooth Write Blue Pen Set','Black Gel Pen Pack','HB Pencil Set of 12','Colour Pencil Box 24 Shades','Hardcover School Notebook','A4 Exercise Book Set','Geometry Box with Compass','30 cm Clear Ruler','School Backpack Navy','Zipper Pencil Case','Watercolour Paint Set','Kids Safety Scissors','Glue Stick Pack','Highlighter Set','Drawing Paper Pad','Graph Notebook Pack','Blue Ballpoint Pens','Mechanical Pencil Set','Mini Stapler Kit','Crayon Box 24 Colours','School Eraser Pack'] },
  ]
  const shirtPhotos = ['photo-1598033129183-c4f50c736f10','photo-1603252109303-2751441dd157','photo-1620012253295-c15a3e9e4a9a','photo-1596755094514-f87e34085b2c','photo-1598032895397-b9472444bf93','photo-1602810318383-e386cc2a3ccf']
  const schoolPhotos = ['photo-1503919005314-30d93d07d823','photo-1503342217505-b0a15ec3261c','photo-1519238263530-99bdd11df2ea','photo-1519457431-44ccd64a579b']
  const supplyPhotos = ['photo-1583485088034-697b5bc54ccd','photo-1455390582262-044cdead277a','photo-1513475382585-d06e58bcb0e0','photo-1517842645767-c639042777db','photo-1453738773917-9c3eff1db985','photo-1452860606245-08befc0ff44b']
  const photos: Record<string, string[]> = { 'demo-formal': shirtPhotos, 'demo-school-shirt': schoolPhotos, 'demo-shorts': schoolPhotos, 'demo-stationery': supplyPhotos }
  let n = 0
  return groups.flatMap(group => group.names.slice(0, group.category === 'demo-formal' ? 15 : group.category === 'demo-school-shirt' ? 13 : group.category === 'demo-shorts' ? 11 : 11).map((name, index) => {
    const photo = photos[group.category][index % photos[group.category].length]
    const price = group.category === 'demo-stationery' ? 40 + (index % 7) * 35 : group.category === 'demo-shorts' ? 450 + (index % 5) * 100 : 650 + (index % 8) * 150
    n += 1
    return { id: `demo-product-${n}`, name, slug: `demo-product-${n}`, description: name, short_description: group.category === 'demo-stationery' ? 'School stationery' : 'Comfortable, everyday fit', price, sale_price: index % 4 === 0 ? Math.round(price * .9) : null, stock_quantity: 20 + index, category_id: group.category, vendor_id: 'demo-vendor', image_url: `https://images.unsplash.com/${photo}?auto=format&fit=crop&w=700&q=85`, status: 'active', is_featured: index % 5 === 0, is_active: true, tags: group.category.replace('demo-', '').replaceAll('-', ',') }
  }))
})()

function App() {
  const [products, setProducts] = useState<Product[]>([])
  const [categories, setCategories] = useState<Category[]>([])
  const [vendors, setVendors] = useState<Vendor[]>([])
  const [category, setCategory] = useState('all')
  const [query, setQuery] = useState('')
  const [sort, setSort] = useState('featured')
  const [colorFilter, setColorFilter] = useState('all')
  const [maxBudget, setMaxBudget] = useState('any')
  const [discountOnly, setDiscountOnly] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [cart, setCart] = useState<Record<string, number>>(() => JSON.parse(localStorage.getItem('myshop-cart') || '{}'))
  const [saved, setSaved] = useState<string[]>(() => JSON.parse(localStorage.getItem('myshop-wishlist') || '[]'))
  const [authOpen, setAuthOpen] = useState(false)
  const [register, setRegister] = useState(false)
  const [authMessage, setAuthMessage] = useState('')
  const [busy, setBusy] = useState(false)
  const [accountName, setAccountName] = useState(() => localStorage.getItem('myshop-account-name') || '')
  const [checkoutOpen, setCheckoutOpen] = useState(false)
  const [sellerOpen, setSellerOpen] = useState(false)
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const [paymentMethod, setPaymentMethod] = useState('cod')
  const [checkoutMessage, setCheckoutMessage] = useState('')
  const [orders, setOrders] = useState<{ id: string; items: Record<string, number>; total: number; method: string; status: string; date: string; name?: string; phone?: string; city?: string; address?: string }[]>(() => JSON.parse(localStorage.getItem('myshop-orders') || '[]'))
  const [reviews, setReviews] = useState<{ name: string; text: string; rating: number }[]>(() => JSON.parse(localStorage.getItem('myshop-reviews') || '[]'))
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null)
  const [selectedSize, setSelectedSize] = useState('')
  const [detailImage, setDetailImage] = useState('')
  const count = Object.values(cart).reduce((a, b) => a + b, 0)

  useEffect(() => {
    Promise.all([productApi.getAll({ limit: 100, is_active: true }), categoryApi.getAll({ limit: 100, is_active: true })])
      .then(([p, c]) => { setProducts([...p.data.products, ...demoProducts]); setCategories([...c.data.categories, ...demoCategories]); setError(''); vendorApi.getAll().then(result => setVendors(result.data.vendors)).catch(() => setVendors([])) })
      .catch(() => { setProducts(demoProducts); setCategories(demoCategories); setError('Showing the school and clothing collection. Start the shop API to load your saved products.') })
      .finally(() => setLoading(false))
  }, [])
  useEffect(() => { localStorage.setItem('myshop-cart', JSON.stringify(cart)) }, [cart])
  useEffect(() => { localStorage.setItem('myshop-orders', JSON.stringify(orders)) }, [orders])
  useEffect(() => { localStorage.setItem('myshop-reviews', JSON.stringify(reviews)) }, [reviews])
  useEffect(() => { localStorage.setItem('myshop-wishlist', JSON.stringify(saved)) }, [saved])
  useEffect(() => {
    const handleBack = () => { setSelectedProduct(null); setSelectedSize('') }
    window.addEventListener('popstate', handleBack)
    return () => window.removeEventListener('popstate', handleBack)
  }, [])

  const visible = useMemo(() => {
    const result = smartProductMatches(products, query, discountOnly).filter(p => (category === 'all' || p.category_id === category) && p.status !== 'draft' && (colorFilter === 'all' || `${p.name} ${p.description || ''} ${p.tags || ''}`.toLowerCase().includes(colorFilter)) && (maxBudget === 'any' || (p.sale_price ?? p.price) <= Number(maxBudget)))
    if (sort === 'low') result.sort((a, b) => (a.sale_price ?? a.price) - (b.sale_price ?? b.price))
    if (sort === 'high') result.sort((a, b) => (b.sale_price ?? b.price) - (a.sale_price ?? a.price))
    if (sort === 'featured') result.sort((a, b) => Number(b.is_featured) - Number(a.is_featured) || Number(Boolean(b.sale_price)) - Number(Boolean(a.sale_price)))
    return result
  }, [products, category, query, sort, discountOnly, colorFilter, maxBudget])
  const add = (id: string) => setCart(current => ({ ...current, [id]: (current[id] || 0) + 1 }))
  function markSignedIn(name: string, email: string, demo = false) {
    setAccountName(name || email)
    localStorage.setItem('myshop-account-name', name || email)
    localStorage.setItem('myshop-account-email', email)
    localStorage.setItem('myshop-auth-mode', demo ? 'demo' : 'server')
  }
  const subtotal = Object.entries(cart).reduce((sum, [id, qty]) => { const p = products.find(item => item.id === id); return sum + (p ? (p.sale_price ?? p.price) * qty : 0) }, 0)
  function placeOrder(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!count) return
    const form = new FormData(event.currentTarget)
    const order = { id: `MS-${Date.now().toString().slice(-7)}`, items: { ...cart }, total: subtotal, method: paymentMethod, status: 'Pending confirmation', date: new Date().toLocaleDateString('en-BD'), name: String(form.get('name')), phone: String(form.get('phone')), city: String(form.get('city')), address: String(form.get('address')) }
    setOrders(current => [order, ...current]); setCart({}); setCheckoutMessage(`Order ${order.id} placed. We’ll confirm it shortly.`); setCheckoutOpen(false)
  }
  function openProduct(product: Product) {
    setSelectedProduct(product)
    setDetailImage(product.image_url || '')
    setSelectedSize('')
    window.history.pushState({ productId: product.id }, '', `#product/${product.id}`)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }
  function closeProduct() {
    setSelectedProduct(null)
    setSelectedSize('')
    window.history.pushState({}, '', '#collection')
  }

  async function submitAuth(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setBusy(true)
    setAuthMessage('')
    const data = new FormData(event.currentTarget)
    const email = String(data.get('email') || '').trim().toLowerCase()
    const password = String(data.get('password') || '')
    const fullName = String(data.get('name') || '').trim()
    const canUseLocalDemo = (error: any) => !error.response || error.response.status >= 500
    try {
      if (register) {
        try {
          await authApi.register({ full_name: fullName, email, password })
          try {
            const response = await authApi.login({ email, password })
            localStorage.setItem('token', response.data.access_token)
            markSignedIn(fullName || email, email)
            setAuthMessage('Your account is ready. You are signed in.')
            window.setTimeout(() => setAuthOpen(false), 1100)
          } catch {
            setRegister(false)
            setAuthMessage('Account created. Sign in with your email and password.')
          }
        } catch (error: any) {
          if (!canUseLocalDemo(error)) {
            setAuthMessage(authErrorMessage(error))
            return
          }
          const accounts = readDemoAccounts()
          if (accounts.some(account => account.email === email)) {
            setAuthMessage('A demo account with this email already exists. Sign in instead.')
            setRegister(false)
            return
          }
          const salt = bytesToHex(crypto.getRandomValues(new Uint8Array(16)))
          const password_hash = await hashDemoPassword(password, salt)
          localStorage.setItem('myshop-demo-accounts', JSON.stringify([...accounts, { full_name: fullName, email, salt, password_hash }]))
          markSignedIn(fullName, email, true)
          setAuthMessage('Demo account created on this browser. You are signed in.')
          window.setTimeout(() => setAuthOpen(false), 1400)
        }
      } else {
        try {
          const response = await authApi.login({ email, password })
          localStorage.setItem('token', response.data.access_token)
          const profile = await authApi.me().then(result => result.data).catch(() => null)
          markSignedIn(profile?.full_name || email, email)
          setAuthMessage('You are signed in. Welcome to MyShop!')
          window.setTimeout(() => setAuthOpen(false), 900)
        } catch (error: any) {
          const accounts = readDemoAccounts()
          const localAccount = accounts.find(account => account.email === email)
          if (localAccount && (!error.response || error.response.status === 401 || error.response.status >= 500)) {
            const candidate = await hashDemoPassword(password, localAccount.salt)
            if (candidate === localAccount.password_hash) {
              localStorage.removeItem('token')
              markSignedIn(localAccount.full_name, email, true)
              setAuthMessage('Signed in with your browser demo account.')
              window.setTimeout(() => setAuthOpen(false), 1100)
              return
            }
          }
          setAuthMessage(authErrorMessage(error))
        }
      }
    } catch {
      setAuthMessage('Demo account could not be saved in this browser. Use localhost or HTTPS and try again.')
    } finally {
      setBusy(false)
    }
  }

  return <div className={selectedProduct ? 'shop product-mode' : 'shop'}>
    <div className="announcement">A little something for your everyday <span>✳</span> Free delivery on orders over ৳2,000</div>
    <header className="header"><a className="brand" href="#home">my<span>shop</span><i>.</i></a><nav className={mobileMenuOpen ? "mobile-nav-open" : ""} onClick={() => setMobileMenuOpen(false)}><a href="#collection">Shop</a><a href="#categories">Collections</a><a href="#orders">Orders</a><a href="#reviews">Reviews</a></nav><div className="header-actions"><label className="searchbox"><Search size={17}/><input aria-label="Search products" placeholder="Search shirts, colors, price..." value={query} onChange={e => setQuery(e.target.value)}/><kbd>⌘ K</kbd></label><button className="icon-button seller-link" onClick={() => setSellerOpen(true)}>Sell on MyShop</button><button className="icon-button account" onClick={() => { if (accountName) { setAccountName(''); localStorage.removeItem('token'); localStorage.removeItem('myshop-account-name'); localStorage.removeItem('myshop-account-email'); localStorage.removeItem('myshop-auth-mode') } else { setAuthOpen(true); setAuthMessage('') } }}>{accountName ? `Hi, ${accountName.split(' ')[0]} | Sign out` : 'Sign in'}</button><button className="icon-button cart-button" onClick={() => setCheckoutOpen(true)}><ShoppingBag size={20}/><span>Bag</span><b>{count}</b></button><button className="mobile-menu" aria-label={mobileMenuOpen ? "Close menu" : "Open menu"} aria-expanded={mobileMenuOpen} onClick={() => setMobileMenuOpen(open => !open)}><Menu/></button></div></header>
    <main id="home">
      {selectedProduct && <section className="product-detail"><button className="detail-back" onClick={closeProduct}>← Back to products</button><div className="detail-layout"><div className="detail-gallery"><div className="detail-main-image"><img src={detailImage || selectedProduct.image_url || ''} alt={selectedProduct.name}/><button className={saved.includes(selectedProduct.id) ? 'heart saved' : 'heart'} onClick={() => setSaved(current => current.includes(selectedProduct.id) ? current.filter(id => id !== selectedProduct.id) : [...current, selectedProduct.id])}><Heart fill={saved.includes(selectedProduct.id) ? 'currentColor' : 'none'}/></button></div><div className="detail-thumbnails">{[selectedProduct.image_url, ...products.filter(p => p.category_id === selectedProduct.category_id && p.id !== selectedProduct.id).slice(0, 3).map(p => p.image_url)].filter(Boolean).map((image, index) => <button className={detailImage === image ? 'selected' : ''} key={`${image}-${index}`} onClick={() => setDetailImage(image || '')}><img src={image || ''} alt={`${selectedProduct.name} view ${index + 1}`}/></button>)}</div></div><div className="detail-info"><span className="section-kicker">{categories.find(c => c.id === selectedProduct.category_id)?.name || 'MYSHOP COLLECTION'}</span><h1>{selectedProduct.name}</h1><p className="detail-stock">{selectedProduct.stock_quantity > 0 ? 'Select size to see stock · In stock' : 'Out of stock'}</p><strong className="detail-price">{money(selectedProduct.sale_price ?? selectedProduct.price)} {selectedProduct.sale_price && <del>{money(selectedProduct.price)}</del>}</strong><div className="detail-option"><b>PRODUCT COLOR</b><button className="color-swatch" aria-label="Selected product color" onClick={() => setDetailImage(selectedProduct.image_url || '')}><img src={selectedProduct.image_url || ''} alt=""/></button></div>{selectedProduct.category_id !== 'demo-stationery' && <div className="detail-option"><b>SELECT SIZE</b><div className="size-options">{['S', 'M', 'L', 'XL', 'XXL'].map(size => <button className={selectedSize === size ? 'active' : ''} key={size} onClick={() => setSelectedSize(size)}>{size}</button>)}</div></div>}<div className="detail-actions"><button onClick={() => { add(selectedProduct.id); setCheckoutMessage(`${selectedProduct.name} added to your bag.`) }}><ShoppingBag size={16}/> Add to cart</button><button className="buy-now" onClick={() => { add(selectedProduct.id); setCheckoutOpen(true) }}><ShoppingBag size={16}/> Buy now</button></div><div className="detail-accordions"><details><summary>Find in store</summary><p>Available online for delivery across Bangladesh. Check availability with the seller before visiting a store.</p></details><details open><summary>Description</summary><p>{selectedProduct.description || selectedProduct.short_description || selectedProduct.name}. Made for comfortable everyday use. Product color may vary slightly due to photographic lighting.</p><p><b>Style code:</b> {selectedProduct.slug.toUpperCase()}<br/><b>Fitting:</b> Regular fit<br/><b>Care:</b> Wash with similar colors and follow the garment label.</p></details><details><summary>Product care</summary><p>For shirts and shorts, machine wash cold with like colors. For stationery, keep dry and store in a cool place.</p></details><details><summary>Shipping info</summary><p>Delivery is available throughout Bangladesh. Delivery charge and estimated date are confirmed at checkout.</p></details><details><summary>Exchange policy</summary><p>Contact the seller for size exchanges or damaged-item support. Keep the product unused with its packaging.</p></details></div></div></div><section className="related-products"><div className="related-heading"><span className="section-kicker">MORE TO EXPLORE</span><h2>You may also like</h2></div><div className="product-grid">{products.filter(p => p.category_id === selectedProduct.category_id && p.id !== selectedProduct.id).slice(0, 4).map((product, index) => <article className="product-card" key={product.id} onClick={() => openProduct(product)}><div className={`product-image tone-${index % 6}`}><img src={product.image_url || ''} alt={product.name}/><button className="quick-add" onClick={event => { event.stopPropagation(); add(product.id) }}>Add to cart <span>+</span></button></div><div className="product-meta"><h3>{product.name}</h3><strong>{money(product.sale_price ?? product.price)}</strong></div></article>)}</div></section></section>}
      <section className="hero"><div className="hero-copy"><div className="eyebrow"><span/> MADE FOR THE LITTLE MOMENTS</div><h1>Good things,<br/><em>well chosen.</em></h1><p>Thoughtful finds for your home, your routine, and all the in-between. A better kind of everyday starts here.</p><a className="primary-button" href="#collection">Explore the collection <ArrowRight size={17}/></a><div className="hero-note"><div className="avatar-stack"><i>✿</i><i>♡</i><i>✳</i></div><span>Loved by 2,400+ happy homes</span></div></div><div className="hero-art"><img src="/images/hero-lifestyle.jpg" alt="A warm, sunlit home with carefully chosen everyday objects" onError={e => { e.currentTarget.style.display = 'none' }}/><div className="art-fallback"><div className="sun"/><div className="vase vase-one"/><div className="vase vase-two"/><div className="plant">✿</div><div className="art-caption">THE SLOW LIVING EDIT <b>№ 01</b></div></div><div className="floating-card"><span>THE GOOD<br/>STUFF</span><i>↗</i></div><div className="hero-sticker">made with<br/>intention <span>✳</span></div></div></section>
      <section className="category-strip" id="categories"><div><span className="section-kicker">A GOOD PLACE TO START</span><h2>Find your kind of thing</h2></div><div className="category-chips"><button className={category === 'all' ? 'chip active' : 'chip'} onClick={() => setCategory('all')}>Everything <span>{products.length}</span></button>{categories.map(c => <button key={c.id} className={category === c.id ? 'chip active' : 'chip'} onClick={() => setCategory(c.id)}>{c.name}</button>)}</div><button className={discountOnly ? "chip active discount-chip" : "chip discount-chip"} onClick={() => setDiscountOnly(!discountOnly)}>On sale <span>{products.filter(p => p.sale_price).length}</span></button><button className="circle-arrow" onClick={() => document.getElementById('collection')?.scrollIntoView({ behavior: 'smooth' })} aria-label="Browse collection"><ArrowRight size={18}/></button></section>
      <section className="collection" id="collection"><div className="collection-heading"><div><span className="section-kicker">INFINITY SCHOOL & EVERYDAY COLLECTION</span><h2>Formal shirts, schoolwear & supplies</h2></div><div className="collection-tools"><span>{visible.length} products</span><select className="catalog-filter" aria-label="Filter by color" value={colorFilter} onChange={event => setColorFilter(event.target.value)}><option value="all">All colors</option><option value="navy">Navy</option><option value="blue">Blue</option><option value="white">White</option><option value="black">Black</option><option value="pink">Pink</option><option value="grey">Grey</option></select><select className="catalog-filter" aria-label="Filter by maximum price" value={maxBudget} onChange={event => setMaxBudget(event.target.value)}><option value="any">Any price</option><option value="500">Under BDT 500</option><option value="1000">Under BDT 1,000</option><option value="2000">Under BDT 2,000</option><option value="3000">Under BDT 3,000</option></select><label><SlidersHorizontal size={15}/><select value={sort} onChange={e => setSort(e.target.value)} aria-label="Sort products"><option value="featured">Sort: Featured</option><option value="low">Price: low to high</option><option value="high">Price: high to low</option></select><ChevronDown size={14}/></label></div></div>
        {error && <div className="notice"><span>{error}</span><button onClick={() => window.location.reload()}>Try again</button></div>}
        {loading ? <div className="loading-grid">{[1,2,3,4].map(n => <div className="skeleton" key={n}/>)}</div> : visible.length ? <div className="product-grid">{visible.map((p, i) => <article className="product-card" key={p.id} onClick={() => openProduct(p)} role="button" tabIndex={0} onKeyDown={event => { if (event.key === 'Enter') openProduct(p) }}><div className={`product-image tone-${i % 6}`}><img src={p.image_url || `https://images.unsplash.com/photo-${['1490312278390-ab64016e0aa9','1602143407151-7111542de6e8','1578749556568-bc2c40e68b61','1544816155-12df9643f363','1523275335684-37898b6baf30','1611930022073-b7a4ba5fcccd'][i % 6]}?auto=format&fit=crop&w=700&q=80`} alt={p.name} loading="lazy" onError={e => { e.currentTarget.style.display = 'none' }}/><span className="product-label">{p.is_featured ? 'A FAVOURITE' : p.stock_quantity <= 5 ? 'ALMOST GONE' : 'GOOD FIND'}</span>{p.sale_price && <span className="discount-badge">{Math.round((1 - p.sale_price / p.price) * 100)}% OFF</span>}<button aria-label="Save product" className={saved.includes(p.id) ? 'heart saved' : 'heart'} onClick={event => { event.stopPropagation(); setSaved(a => a.includes(p.id) ? a.filter(id => id !== p.id) : [...a, p.id]) }}><Heart size={17} fill={saved.includes(p.id) ? 'currentColor' : 'none'}/></button><button className="quick-add" onClick={event => { event.stopPropagation(); add(p.id) }}>{cart[p.id] ? <><Check size={16}/> Added · {cart[p.id]}</> : <>Add to bag <span>+</span></>}</button></div><div className="product-meta"><div><h3>{p.name}</h3><p>{vendors.find(v => v.id === p.vendor_id)?.store_name || p.short_description || p.category_id && categories.find(c => c.id === p.category_id)?.name || 'Thoughtfully picked for you'}</p></div><strong>{p.sale_price ? <><del>{money(p.price)}</del> {money(p.sale_price)}</> : money(p.price)}</strong></div></article>)}</div> : <div className="empty"><span>✳</span><h3>Nothing on this shelf just yet.</h3><p>Try another category or search for something else.</p><button onClick={() => { setCategory('all'); setQuery('') }}>See everything</button></div>}
      </section>
      <section className="story" id="about"><div className="story-mark">m<span>.</span></div><div><span className="section-kicker">A SMALL SHOP WITH A BIG HEART</span><h2>Less scrolling.<br/><em>More loving what you find.</em></h2><p>We believe the things around us should earn their place. So we look for the useful, the lovely, and the made-to-last — and bring them together in one happy little shop.</p><a href="#collection">A little more about us <ArrowRight size={16}/></a></div><div className="story-doodle">✳<span>♡</span>✿</div></section>
      <section className="orders-section" id="orders"><div className="orders-page-head"><div><span className="section-kicker">MY ACCOUNT</span><h2>Orders & delivery</h2><p>Track your purchases and delivery details in one place.</p></div><PackageCheck size={32}/></div>{checkoutMessage && <div className="notice"><span>{checkoutMessage}</span><button onClick={() => setCheckoutMessage('')}>Dismiss</button></div>}{orders.length ? <div className="orders-list">{orders.map(order => { const progress = order.status === 'Delivered' ? 3 : order.status === 'Shipped' ? 2 : order.status === 'Confirmed' || order.status === 'Accepted' ? 1 : 0; return <article className="order-card" key={order.id}><div className="order-card-head"><div><b>Order {order.id}</b><small>Placed {order.date} ? {order.method === 'cod' ? 'Cash on delivery' : order.method.toUpperCase()}</small></div><span className={`order-status ${progress > 0 ? 'accepted' : ''}`}>{order.status}</span></div><div className="order-card-body"><div className="order-items">{Object.entries(order.items).map(([id, qty]) => { const product = products.find(p => p.id === id); return <div className="order-product" key={id}><img src={product?.image_url || ''} alt=""/><span>{product?.name || 'Product'} <small>Qty {qty}</small></span></div> })}</div><div className="order-delivery"><b>Delivering to</b><span>{order.name || 'Customer'}{order.phone ? ` ? ${order.phone}` : ''}</span><span>{[order.address, order.city].filter(Boolean).join(', ') || 'Address added at checkout'}</span><strong>{money(order.total)}</strong></div></div><div className="delivery-progress">{['Order placed', 'Confirmed', 'On the way', 'Delivered'].map((label, index) => <div className={index <= progress ? 'progress-step done' : 'progress-step'} key={label}><span>{index < progress ? '?' : index + 1}</span><small>{label}</small></div>)}</div></article> })}</div> : <div className="empty order-empty"><PackageCheck/><h3>Your orders will show up here</h3><p>After checkout, you can review your order and delivery progress here.</p><a href="#collection">Browse products</a></div>}<p className="order-note">Order and delivery information in this demo is saved in this browser.</p></section>
      <section className="reviews-section" id="reviews"><div className="section-title"><div><span className="section-kicker">KIND WORDS FROM OUR COMMUNITY</span><h2>Customer reviews</h2></div><div className="review-score"><Star fill="currentColor"/><b>{reviews.length ? (reviews.reduce((sum, review) => sum + review.rating, 0) / reviews.length).toFixed(1) : "New"}</b><span>{reviews.length ? `from ${reviews.length} reviews` : "be the first to review"}</span></div></div><div className="review-grid">{reviews.map((review, i) => <article className="review-card" key={`${review.name}-${i}`}><div className="stars">{Array.from({ length: review.rating }, (_, n) => <Star key={n} size={13} fill="currentColor"/>)}</div><p>“{review.text}”</p><b>{review.name}</b><small>Shopper review</small></article>)}</div><form className="review-form" onSubmit={event => { event.preventDefault(); const data = new FormData(event.currentTarget); setReviews(current => [{ name: String(data.get('name')), text: String(data.get('text')), rating: Number(data.get('rating')) }, ...current]); event.currentTarget.reset() }}><span className="section-kicker">SHARE YOUR EXPERIENCE</span><input name="name" placeholder="Your name" required/><select name="rating" aria-label="Rating"><option value="5">★★★★★ Excellent</option><option value="4">★★★★☆ Great</option><option value="3">★★★☆☆ Good</option></select><input name="text" placeholder="Write a short review" required/><button className="primary-button">Post review <ArrowRight size={15}/></button></form></section>
    </main><footer><a className="brand" href="#home">my<span>shop</span><i>.</i></a><span>A happier everyday, one good find at a time.</span><small>© MyShop 2026</small></footer>
    {authOpen && <div className="modal-backdrop" onClick={() => setAuthOpen(false)}><section className="auth-modal" onClick={e => e.stopPropagation()}><button className="modal-close" onClick={() => setAuthOpen(false)} aria-label="Close"><X/></button><div className="modal-mark">m.</div><span className="section-kicker">YOUR HAPPY PLACE</span><h2>{register ? 'Join the little shop' : 'Welcome back'}</h2><p>{register ? 'Create an account and keep all your good finds close.' : 'Sign in to pick up right where you left off.'}</p><small className="auth-demo-note">If the API is offline, demo accounts stay in this browser only.</small><form onSubmit={submitAuth}>{register && <label>Your name<input name="name" required minLength={2} autoComplete="name"/></label>}<label>Email address<input name="email" type="email" required autoComplete="email"/></label><label>Password<input name="password" type="password" required minLength={8} autoComplete={register ? 'new-password' : 'current-password'}/></label><button className="primary-button" disabled={busy}>{busy ? 'One moment…' : register ? 'Create my account' : 'Sign in'} <ArrowRight size={16}/></button></form>{authMessage && <div className="auth-message">{authMessage}</div>}<button className="switch-auth" onClick={() => { setRegister(!register); setAuthMessage('') }}>{register ? 'Already have an account? Sign in' : 'New here? Create an account'}</button></section></div>}
    {checkoutOpen && <div className="modal-backdrop" onClick={() => setCheckoutOpen(false)}><section className="checkout-modal" onClick={e => e.stopPropagation()}><button className="modal-close" onClick={() => setCheckoutOpen(false)} aria-label="Close"><X/></button><span className="section-kicker">SECURE CHECKOUT</span><h2>Your shopping bag</h2>{count ? <><div className="checkout-items">{Object.entries(cart).map(([id, qty]) => { const p = products.find(item => item.id === id); if (!p) return null; return <div className="checkout-item" key={id}><img src={p.image_url || ''} alt=""/><div><b>{p.name}</b><small>{money(p.sale_price ?? p.price)} each</small><div className="quantity"><button type="button" onClick={() => setCart(current => { const next = { ...current }; if (qty <= 1) delete next[id]; else next[id]--; return next })}><Minus size={13}/></button><span>{qty}</span><button type="button" onClick={() => add(id)}><Plus size={13}/></button></div></div><strong>{money((p.sale_price ?? p.price) * qty)}</strong></div> })}</div><form className="checkout-form" onSubmit={placeOrder}><div className="checkout-fields"><input name="name" placeholder="Full name" required/><input name="phone" type="tel" placeholder="Phone number" required/><input name="city" placeholder="District / city" required/><input name="address" placeholder="Full delivery address" required/></div><div className="payment-choices"><span className="section-kicker">PAYMENT METHOD</span>{[['cod', 'Cash on delivery'], ['bkash', 'bKash'], ['nagad', 'Nagad']].map(([value, label]) => <label key={value} className={paymentMethod === value ? 'payment-choice selected' : 'payment-choice'}><input type="radio" name="payment" value={value} checked={paymentMethod === value} onChange={() => setPaymentMethod(value)}/><span className={`payment-logo ${value}`}>{value === 'cod' ? '৳' : value === 'bkash' ? 'bK' : 'N'}</span>{label}</label>)}</div>{paymentMethod !== 'cod' && <p className="gateway-note">{paymentMethod === 'bkash' ? 'bKash' : 'Nagad'} merchant setup and server-side verification are required. This preview records your preferred method but does not collect or charge payment.</p>}<div className="checkout-total"><span>Subtotal · delivery confirmed by seller</span><strong>{money(subtotal)}</strong></div><button className="primary-button checkout-submit">Place order <ArrowRight size={16}/></button></form></> : <div className="empty"><ShoppingBag/><h3>Your bag is waiting</h3><p>Add a find you love and it’ll be right here.</p></div>}</section></div>}
    <SellerPortal open={sellerOpen} onClose={() => setSellerOpen(false)} onRequestSignIn={() => { setSellerOpen(false); setRegister(false); setAuthMessage('Sign in or create a customer account to apply as a seller.'); setAuthOpen(true) }}/>
    <ChatWidget/>
  </div>
}

export default App
