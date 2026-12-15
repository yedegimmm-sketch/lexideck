# lexideck (Türkçe özet)

Düz bir kelime listesini (CSV) **Anki destesine** çevirir ya da doğrudan terminalde **aralıklı tekrar** (spaced repetition, SM-2 algoritması) ile çalıştırır. Her dil çifti için çalışır; Almanca isimlerde artikeller renklendirilir (der mavi, die kırmızı, das yeşil).

- Hesap, bulut, takip yok: kelime listesi sizin CSV dosyanız olarak kalır.
- Araç içeriği değiştirmez veya kendiliğinden eklemez; yalnızca verdiğiniz listeyi dönüştürür ve zamanlar.
- Düzenlenmiş desteyi Anki'ye tekrar aktarınca mevcut kartlar güncellenir, kopya oluşmaz.

## Kurulum ve kullanım

```bash
pip install "lexideck[anki]"
lexideck check  kelimeler.csv        # tekrar eden kayıt ve hatalı örnek cümle kontrolü
lexideck build  kelimeler.csv -n "Almanca A1"   # Anki için .apkg üretir
lexideck quiz   kelimeler.csv        # terminalde tekrar; ilerleme dosyanın yanına kaydedilir
```

CSV sütunları: `front` (kelime), `back` (anlamı) zorunlu; `article`, `example`, `note`, `tags` isteğe bağlı. Örnek: `examples/german_basics.csv`.

Quiz sırasında Enter ile cevabı açın, kendinizi puanlayın: `1` tekrar, `2` zor, `3` iyi, `4` kolay, `q` çık ve kaydet.
