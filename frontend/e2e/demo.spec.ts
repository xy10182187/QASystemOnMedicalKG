import { expect, test } from '@playwright/test'

test('runs the diabetes graph and evidence-linked Q&A flow', async ({ page }) => {
  await page.goto('/')

  await expect(page.getByRole('heading', { name: '医疗知识图谱' })).toBeVisible()
  await expect(page.getByText('本地服务已就绪')).toBeVisible()

  await page.getByRole('button', { name: /糖尿病/ }).first().click()
  await expect(page.getByRole('img', { name: '医疗知识图谱关系图' })).toBeVisible()

  const composer = page.getByRole('textbox', { name: '医疗问题' })
  await composer.fill('糖尿病有哪些症状？')
  await page.getByRole('button', { name: '发送问题' }).click()

  const drawer = page.getByRole('complementary', { name: '答案依据' })
  await expect(drawer).toBeVisible()
  await expect(drawer.getByText('疾病症状')).toBeVisible()
  await expect(drawer.getByText('仅用于知识展示，不构成医疗建议')).toBeVisible()
  await expect(page.locator('[data-highlighted="true"]')).toHaveCount(1)
})
